"""Body language analysis using MediaPipe — server-side, frame-based, no video stored."""

from dataclasses import dataclass, field
from typing import List, Optional

try:
    import mediapipe as mp
    import numpy as np
    _MEDIAPIPE_AVAILABLE = True
except ImportError:
    _MEDIAPIPE_AVAILABLE = False


@dataclass
class FrameResult:
    timestamp: float
    face_visible: bool = False
    face_centered: bool = False
    face_size_ratio: float = 0.0  # face height / frame height
    gaze_toward_camera: bool = False
    eye_contact_score: float = 0.0  # 0–1
    posture_upright: bool = False
    shoulder_symmetry: float = 0.0  # 0–1, 1 = level
    nose_x: float = 0.5  # normalised 0–1
    nose_y: float = 0.5
    shoulder_mid_x: float = 0.5
    shoulder_mid_y: float = 0.5
    hands_visible: bool = False


class BodyLanguageAnalyser:
    """Processes individual video frames and accumulates per-frame results."""

    def __init__(self):
        if not _MEDIAPIPE_AVAILABLE:
            self._available = False
            return
        try:
            self._pose = mp.solutions.pose.Pose(
                static_image_mode=False,
                model_complexity=0,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5,
            )
            self._face = mp.solutions.face_mesh.FaceMesh(
                static_image_mode=False,
                refine_landmarks=True,  # enables iris landmarks 468/473
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5,
            )
            self._hands = mp.solutions.hands.Hands(
                static_image_mode=False,
                max_num_hands=2,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5,
            )
            self._available = True
        except (AttributeError, Exception):
            self._available = False

    @property
    def available(self):
        return self._available

    def analyse_frame(self, rgb_bytes: bytes, width: int, height: int, timestamp: float) -> Optional[FrameResult]:
        if not self._available or not rgb_bytes:
            return None
        try:
            frame = np.frombuffer(rgb_bytes, dtype=np.uint8).reshape(height, width, 3)
        except Exception:
            return None

        result = FrameResult(timestamp=timestamp)

        # --- Face mesh (iris landmarks enabled) ---
        face_res = self._face.process(frame)
        if face_res.multi_face_landmarks:
            lms = face_res.multi_face_landmarks[0].landmark
            result.face_visible = True

            # Nose tip = landmark 1
            nose = lms[1]
            result.nose_x = nose.x
            result.nose_y = nose.y

            # Face size: distance between forehead (10) and chin (152)
            forehead_y = lms[10].y
            chin_y = lms[152].y
            result.face_size_ratio = abs(chin_y - forehead_y)

            # Face centred: nose x within 0.3–0.7, y within 0.2–0.7
            result.face_centered = (0.3 <= nose.x <= 0.7) and (0.2 <= nose.y <= 0.7)

            # Eye contact via iris vs eye-corner positions
            # Left iris=468, right iris=473
            # Left eye corners: inner=133, outer=33; right eye corners: inner=362, outer=263
            if len(lms) > 473:
                li = lms[468]
                ri = lms[473]
                l_inner = lms[133]
                l_outer = lms[33]
                r_inner = lms[362]
                r_outer = lms[263]

                def _iris_ratio(iris, inner, outer):
                    span = abs(outer.x - inner.x)
                    if span < 1e-6:
                        return 0.5
                    return (iris.x - min(inner.x, outer.x)) / span

                l_ratio = _iris_ratio(li, l_inner, l_outer)
                r_ratio = _iris_ratio(ri, r_inner, r_outer)
                # Both irises centred (0.3–0.7) = looking toward camera
                centred = (0.3 <= l_ratio <= 0.7) and (0.3 <= r_ratio <= 0.7)
                result.gaze_toward_camera = centred
                # Score: how close both irises are to 0.5
                l_dev = abs(l_ratio - 0.5)
                r_dev = abs(r_ratio - 0.5)
                result.eye_contact_score = max(0.0, 1.0 - (l_dev + r_dev) * 2)

        # --- Pose (shoulders, upright posture) ---
        pose_res = self._pose.process(frame)
        if pose_res.pose_landmarks:
            lms = pose_res.pose_landmarks.landmark
            # LEFT_SHOULDER=11, RIGHT_SHOULDER=12
            ls = lms[11]
            rs = lms[12]
            result.shoulder_mid_x = (ls.x + rs.x) / 2
            result.shoulder_mid_y = (ls.y + rs.y) / 2
            # Symmetry: how level the shoulders are (1=perfectly level)
            shoulder_tilt = abs(ls.y - rs.y)
            result.shoulder_symmetry = max(0.0, 1.0 - shoulder_tilt * 10)
            # Upright: shoulders visible, mid-y in upper 60% of frame
            result.posture_upright = result.shoulder_mid_y < 0.6

        # --- Hands ---
        hand_res = self._hands.process(frame)
        result.hands_visible = bool(hand_res.multi_hand_landmarks)

        return result

    def close(self):
        if self._available:
            self._pose.close()
            self._face.close()
            self._hands.close()


# ── Metric helpers ─────────────────────────────────────────────────────────────

def _posture_label(upright_ratio: float) -> str:
    if upright_ratio >= 0.75:
        return "Good — upright and stable"
    if upright_ratio >= 0.5:
        return "Fair — occasional slouching observed"
    return "Needs work — frequent slouching or leaning detected"


def _gaze_label(eye_contact_ratio: float) -> str:
    if eye_contact_ratio >= 0.7:
        return "Strong — consistent eye contact with camera"
    if eye_contact_ratio >= 0.4:
        return "Moderate — eye contact present but inconsistent"
    return "Weak — camera gaze was infrequent"


def _head_label(nose_std: float) -> str:
    if nose_std < 0.03:
        return "Stable — minimal distracting movement"
    if nose_std < 0.07:
        return "Moderate — some head movement present"
    return "Excessive — frequent or large head movements detected"


def _gesture_label(hands_ratio: float) -> str:
    if hands_ratio >= 0.4:
        return "Active — hands visible and gesturing regularly"
    if hands_ratio >= 0.1:
        return "Occasional — some hand gestures present"
    return "Limited — hands rarely visible in frame"


def _framing_label(centred_ratio: float, avg_face_size: float) -> str:
    if centred_ratio >= 0.7 and 0.15 <= avg_face_size <= 0.55:
        return "Well framed — face centred and appropriately sized"
    if centred_ratio >= 0.4:
        return "Acceptable — framing could be improved"
    return "Poor — face often off-centre or too far/close to camera"


def _body_label(shoulder_std: float) -> str:
    if shoulder_std < 0.02:
        return "Still — minimal distracting body movement"
    if shoulder_std < 0.05:
        return "Some movement — minor shifts present"
    return "Restless — significant body movement detected"


# ── Report compiler ─────────────────────────────────────────────────────────────

def compile_body_report(frame_results: List[FrameResult]) -> dict:
    """Aggregate per-frame measurements into a final body language report."""
    if not frame_results:
        return {"available": False, "reason": "No frames were analysed."}

    n = len(frame_results)
    face_frames = [f for f in frame_results if f.face_visible]
    n_face = len(face_frames)

    if n_face == 0:
        return {
            "available": False,
            "frames_analysed": n,
            "reason": "No face detected in any sampled frame — check camera positioning and lighting.",
        }

    # Posture
    upright_count = sum(1 for f in face_frames if f.posture_upright)
    upright_ratio = upright_count / n_face

    # Eye contact
    gaze_count = sum(1 for f in face_frames if f.gaze_toward_camera)
    gaze_ratio = gaze_count / n_face
    avg_eye_score = sum(f.eye_contact_score for f in face_frames) / n_face

    # Head movement (std dev of nose position)
    nose_xs = [f.nose_x for f in face_frames]
    nose_ys = [f.nose_y for f in face_frames]
    import statistics
    nose_x_std = statistics.pstdev(nose_xs) if len(nose_xs) > 1 else 0.0
    nose_y_std = statistics.pstdev(nose_ys) if len(nose_ys) > 1 else 0.0
    head_movement_std = (nose_x_std + nose_y_std) / 2

    # Gestures
    hands_count = sum(1 for f in face_frames if f.hands_visible)
    hands_ratio = hands_count / n_face

    # Framing
    centred_count = sum(1 for f in face_frames if f.face_centered)
    centred_ratio = centred_count / n_face
    avg_face_size = sum(f.face_size_ratio for f in face_frames) / n_face

    # Body movement (shoulder midpoint std dev)
    pose_frames = [f for f in frame_results if f.shoulder_mid_x != 0.5 or f.shoulder_mid_y != 0.5]
    if len(pose_frames) > 1:
        sh_xs = [f.shoulder_mid_x for f in pose_frames]
        sh_ys = [f.shoulder_mid_y for f in pose_frames]
        sh_std = (statistics.pstdev(sh_xs) + statistics.pstdev(sh_ys)) / 2
    else:
        sh_std = 0.0

    # Overall visual score (0–10)
    score_components = [
        upright_ratio * 2,
        avg_eye_score * 2,
        max(0.0, 1.0 - head_movement_std / 0.07) * 2,
        min(hands_ratio, 1.0) * 1,
        centred_ratio * 2,
        max(0.0, 1.0 - sh_std / 0.05) * 1,
    ]
    overall = round(min(10.0, sum(score_components)), 1)

    return {
        "available": True,
        "frames_analysed": n,
        "face_frames": n_face,
        "overall_score": overall,
        "posture": {
            "score": round(upright_ratio * 10, 1),
            "label": _posture_label(upright_ratio),
            "upright_ratio": round(upright_ratio, 2),
            "suggestions": [
                "Sit or stand straight with shoulders back.",
                "Position your camera at eye level to encourage upright posture.",
            ] if upright_ratio < 0.75 else [],
        },
        "eye_contact": {
            "score": round(avg_eye_score * 10, 1),
            "label": _gaze_label(gaze_ratio),
            "gaze_ratio": round(gaze_ratio, 2),
            "suggestions": [
                "Look directly at your camera lens, not at your screen image.",
                "Place a small sticky note near your camera as a reminder.",
            ] if gaze_ratio < 0.7 else [],
        },
        "head_movement": {
            "label": _head_label(head_movement_std),
            "movement_std": round(head_movement_std, 4),
            "suggestions": [
                "Keep your head still and stable — movement draws attention away from your message.",
                "Practice in front of a mirror to become aware of habitual movement.",
            ] if head_movement_std >= 0.03 else [],
        },
        "gestures": {
            "label": _gesture_label(hands_ratio),
            "hands_visible_ratio": round(hands_ratio, 2),
            "suggestions": [
                "Use deliberate, open-palm gestures to reinforce key points.",
                "Avoid crossing arms or fidgeting — keep gestures purposeful.",
            ] if hands_ratio < 0.1 else [],
        },
        "framing": {
            "score": round(centred_ratio * 10, 1),
            "label": _framing_label(centred_ratio, avg_face_size),
            "centred_ratio": round(centred_ratio, 2),
            "avg_face_size": round(avg_face_size, 3),
            "suggestions": [
                "Position the camera so your face fills roughly the top half of the frame.",
                "Ensure adequate lighting — a window or lamp facing you works well.",
            ] if centred_ratio < 0.7 else [],
        },
        "body_movement": {
            "label": _body_label(sh_std),
            "movement_std": round(sh_std, 4),
            "suggestions": [
                "Plant your feet or sit firmly — avoid swaying or rocking.",
                "Take a breath before answering to settle into a stable position.",
            ] if sh_std >= 0.02 else [],
        },
    }
