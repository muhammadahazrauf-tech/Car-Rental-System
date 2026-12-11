import { useEffect, useRef } from "react";
import socket from "../socket";

// Runs `handler` every time the server emits `event`.
export default function useLive(event, handler) {
  const saved = useRef(handler);
  saved.current = handler;

  useEffect(() => {
    const fn = (data) => saved.current(data);
    socket.on(event, fn);
    return () => socket.off(event, fn);
  }, [event]);
}
