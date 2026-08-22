"""Pipeline steps for the ``analyze`` flow.

Concrete steps composing the end-to-end video analysis pipeline:
ingest (validate the video and materialize a ``FrameReference``), detect
(run the detection engine over the ingested frame), and finalize (build
the completed ``Session`` for the run).
"""

from .detection import DetectionStep
from .finalize import SessionFinalizeStep
from .ingest import IngestStep
from .recognition import RecognitionStep

__all__ = ["DetectionStep", "IngestStep", "RecognitionStep", "SessionFinalizeStep"]
