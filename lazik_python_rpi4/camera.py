import os
import threading
import time
import cv2

os.environ.setdefault("OPENCV_LOG_LEVEL", "SILENT")


class HotPlugCamera:
    """Thread-safe, hot-pluggable USB camera reader that outputs JPEG bytes."""

    def __init__(
        self,
        max_index: int = 4,
        jpeg_quality: int = 70,
        reconnect_interval: float = 1.0,
        width: int | None = None,
        height: int | None = None,
    ):
        self.max_index = max_index
        self.encode_params = [int(cv2.IMWRITE_JPEG_QUALITY), jpeg_quality]
        self.reconnect_interval = reconnect_interval
        self.width = width
        self.height = height

        self._cap: cv2.VideoCapture | None = None
        self._lock = threading.Lock()
        self._last_scan_time = 0.0

    def _connect(self) -> bool:
        now = time.monotonic()
        if now - self._last_scan_time < self.reconnect_interval:
            return False
        self._last_scan_time = now

        for index in range(self.max_index):
            cap = cv2.VideoCapture(index)
            if not cap.isOpened():
                cap.release()
                continue

            if self.width is not None:
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            if self.height is not None:
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)

            ret, _ = cap.read()
            if ret:
                self._cap = cap
                return True

            cap.release()
        return False

    def _disconnect(self) -> None:
        if self._cap is not None:
            self._cap.release()
            self._cap = None

    @property
    def is_connected(self) -> bool:
        return self._cap is not None and self._cap.isOpened()

    def get_frame_bytes(self) -> bytes | None:
        with self._lock:
            if not self.is_connected and not self._connect():
                return None

            ret, frame = self._cap.read()
            if not ret:
                self._disconnect()
                return None

            success, buffer = cv2.imencode(".jpg", frame, self.encode_params)
            return buffer.tobytes() if success else None

    def release(self) -> None:
        with self._lock:
            self._disconnect()
