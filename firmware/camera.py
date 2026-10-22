"""Mast camera: MJPEG stream from the Pi Camera using Picamera2's hardware encoder."""

import io
import logging
import threading

import config

log = logging.getLogger("camera")


class _FrameBuffer(io.BufferedIOBase):
    def __init__(self):
        self.frame = None
        self.condition = threading.Condition()

    def write(self, buf):
        with self.condition:
            self.frame = bytes(buf)
            self.condition.notify_all()
        return len(buf)


class Camera:
    def __init__(self):
        self.available = False
        self._buffer = _FrameBuffer()
        try:
            from picamera2 import Picamera2
            from picamera2.encoders import MJPEGEncoder
            from picamera2.outputs import FileOutput

            self._cam = Picamera2()
            self._cam.configure(self._cam.create_video_configuration(main={"size": config.CAMERA_SIZE}))
            self._cam.start_recording(MJPEGEncoder(), FileOutput(self._buffer))
            self.available = True
        except Exception as e:
            log.warning("Camera not available (%s)", e)

    def frames(self):
        """Yield JPEG frames forever (blocks until each new frame)."""
        while True:
            with self._buffer.condition:
                self._buffer.condition.wait(timeout=2.0)
                frame = self._buffer.frame
            if frame:
                yield frame
