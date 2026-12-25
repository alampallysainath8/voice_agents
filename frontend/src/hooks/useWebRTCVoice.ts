import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "../lib/api";
import type { AgentState } from "../types";

export function useWebRTCVoice(onSessionStarted?: (sessionId: string) => void) {
  const [state, setState] = useState<AgentState>("idle");
  const [isConnected, setIsConnected] = useState(false);
  const [isMuted, setIsMuted] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [sessionId, setSessionId] = useState<string | null>(null);

  const pcRef = useRef<RTCPeerConnection | null>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const audioRef = useRef<HTMLAudioElement | null>(null);

  const disconnect = useCallback(async () => {
    const activeSid = sessionId;
    pcRef.current?.close();
    pcRef.current = null;

    streamRef.current?.getTracks().forEach((track) => track.stop());
    streamRef.current = null;

    if (audioRef.current) {
      audioRef.current.srcObject = null;
    }

    setIsConnected(false);
    setIsMuted(false);
    setState("idle");

    if (activeSid) {
      try {
        await api.endSession(activeSid);
      } catch {
        // best-effort teardown
      }
    }
  }, [sessionId]);

  const connect = useCallback(async () => {
    setError(null);
    setState("connecting");

    try {
      const localStream = await navigator.mediaDevices.getUserMedia({
        audio: {
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true,
        },
        video: false,
      });
      streamRef.current = localStream;

      const pc = new RTCPeerConnection({
        iceServers: [{ urls: "stun:stun.l.google.com:19302" }],
      });
      pcRef.current = pc;

      localStream.getAudioTracks().forEach((track) => pc.addTrack(track, localStream));

      pc.ontrack = (event) => {
        if (audioRef.current) {
          const remoteStream = event.streams[0] ?? new MediaStream([event.track]);
          audioRef.current.srcObject = remoteStream;
          audioRef.current.muted = false;
          audioRef.current.volume = 1.0;
          void audioRef.current.play().catch((err) => {
            console.warn("Remote audio autoplay blocked:", err);
          });
          setState("speaking");
        }
      };

      pc.onconnectionstatechange = () => {
        if (pc.connectionState === "connected") {
          setIsConnected(true);
          setState("listening");
        } else if (
          pc.connectionState === "failed" ||
          pc.connectionState === "disconnected" ||
          pc.connectionState === "closed"
        ) {
          setIsConnected(false);
          setState("idle");
        }
      };

      const offer = await pc.createOffer();
      await pc.setLocalDescription(offer);

      // Wait briefly for ICE gathering so SmallWebRTC receives a complete SDP
      if (pc.iceGatheringState !== "complete") {
        await new Promise<void>((resolve) => {
          const timer = window.setTimeout(resolve, 1200);
          pc.onicegatheringstatechange = () => {
            if (pc.iceGatheringState === "complete") {
              window.clearTimeout(timer);
              resolve();
            }
          };
        });
      }

      const localDesc = pc.localDescription;
      if (!localDesc) throw new Error("Failed to create WebRTC SDP offer.");

      const answer = await api.sendOffer(localDesc.sdp, localDesc.type);
      setSessionId(answer.session_id);
      onSessionStarted?.(answer.session_id);

      await pc.setRemoteDescription({ type: answer.type as RTCSdpType, sdp: answer.sdp });
      setIsConnected(true);
      setState("listening");
    } catch (err) {
      const msg =
        err instanceof Error
          ? err.message
          : "Unable to start voice session. Check microphone permissions and API keys.";
      setError(msg);
      setState("error");
      await disconnect();
    }
  }, [disconnect, onSessionStarted]);

  const toggleMute = useCallback(() => {
    const tracks = streamRef.current?.getAudioTracks() ?? [];
    const nextMuted = !isMuted;
    tracks.forEach((track) => {
      track.enabled = !nextMuted;
    });
    setIsMuted(nextMuted);
  }, [isMuted]);

  useEffect(() => {
    return () => {
      pcRef.current?.close();
      streamRef.current?.getTracks().forEach((track) => track.stop());
    };
  }, []);

  return {
    state,
    setState,
    isConnected,
    isMuted,
    error,
    sessionId,
    setSessionId,
    audioRef,
    connect,
    disconnect,
    toggleMute,
  };
}

