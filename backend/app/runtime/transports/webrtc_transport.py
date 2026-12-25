"""SmallWebRTC transport factory for browser-based real-time audio."""

from __future__ import annotations

from pipecat.transports.base_transport import TransportParams
from pipecat.transports.smallwebrtc.connection import SmallWebRTCConnection
from pipecat.transports.smallwebrtc.transport import SmallWebRTCTransport

from backend.app.core.config import TransportConfig


def create_webrtc_transport(
    connection: SmallWebRTCConnection,
    config: TransportConfig,
) -> SmallWebRTCTransport:
    """Build a SmallWebRTCTransport configured for bidirectional audio."""
    params = TransportParams(
        audio_in_enabled=True,
        audio_out_enabled=True,
        audio_in_sample_rate=config.audio_in_sample_rate,
        audio_out_sample_rate=config.audio_out_sample_rate,
    )
    return SmallWebRTCTransport(webrtc_connection=connection, params=params)

