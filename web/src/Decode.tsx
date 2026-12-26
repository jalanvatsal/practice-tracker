import { useEffect, useState } from "react";

const NOISE = "ｱｳｶｷｻﾂﾃﾅﾊﾋﾐﾒﾗﾘ0123789";
const DURATION_MS = 1600;

/** Text that resolves out of code, left to right, once. */
export function Decode({ text }: { text: string }) {
  const [shown, setShown] = useState(text);

  useEffect(() => {
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const started = performance.now();
    const step = () => {
      const progress = (performance.now() - started) / DURATION_MS;
      const settled = Math.floor(progress * text.length);
      setShown(
        [...text]
          .map((char, i) =>
            i < settled || char === " "
              ? char
              : NOISE[Math.floor(Math.random() * NOISE.length)],
          )
          .join(""),
      );
      if (progress >= 1) clearInterval(timer);
    };
    const timer = setInterval(step, 70);
    step();
    return () => {
      clearInterval(timer);
      setShown(text);
    };
  }, [text]);

  return (
    <span className="decode">
      <span className="sr-only">{text}</span>
      {/* The hidden copy holds the final width so nothing shifts. */}
      <span className="decode-space" aria-hidden="true">{text}</span>
      <span className="decode-text" aria-hidden="true">{shown}</span>
    </span>
  );
}
