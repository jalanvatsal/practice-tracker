import { useEffect, useRef } from "react";

const GLYPHS = "ｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾂﾃﾅﾆﾇﾈﾊﾋﾎﾏﾐﾑﾒﾓﾔﾕﾗﾘﾜ012345789Z:=*+<>";
const CELL = 19;
const FRAME_MS = 1000 / 24;

interface Column {
  head: number;
  speed: number; // rows per second
  length: number;
  strength: number;
  glyphs: string[];
}

const between = (min: number, max: number) => min + Math.random() * (max - min);
const glyph = () => GLYPHS[Math.floor(Math.random() * GLYPHS.length)]!;

function makeColumn(rows: number): Column {
  return {
    head: between(-rows * 0.3, rows * 1.3),
    speed: between(1, 2.8),
    length: between(9, 26),
    strength: between(0.35, 1),
    glyphs: Array.from({ length: rows }, glyph),
  };
}

export function CodeRain({ running }: { running: boolean }) {
  const ref = useRef<HTMLCanvasElement>(null);
  const columns = useRef<Column[]>([]);

  useEffect(() => {
    const canvas = ref.current!;
    const context = canvas.getContext("2d")!;
    const colors = getComputedStyle(document.documentElement);
    const head = colors.getPropertyValue("--rain-head");
    const trail = colors.getPropertyValue("--rain-trail");
    let rows = 0;

    const draw = () => {
      context.clearRect(0, 0, canvas.width, canvas.height);
      columns.current.forEach((column, index) => {
        const first = Math.max(0, Math.ceil(column.head - column.length));
        const last = Math.min(rows - 1, Math.floor(column.head));
        for (let row = first; row <= last; row++) {
          const distance = column.head - row;
          const fadeIn = Math.min(1, distance);
          const fadeOut = (1 - distance / column.length) ** 1.4;
          const isHead = distance < 1.6;
          context.globalAlpha = fadeIn * fadeOut * column.strength * (isHead ? 0.9 : 0.8);
          context.fillStyle = isHead ? head : trail;
          context.fillText(column.glyphs[row]!, (index + 0.5) * CELL, (row + 0.5) * CELL);
        }
      });
    };

    const resize = () => {
      const scale = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = window.innerWidth * scale;
      canvas.height = window.innerHeight * scale;
      context.scale(scale, scale);
      context.font = `${CELL - 5}px "Hiragino Kaku Gothic ProN", "Noto Sans JP", monospace`;
      context.textAlign = "center";
      context.textBaseline = "middle";

      rows = Math.ceil(window.innerHeight / CELL);
      const count = Math.ceil(window.innerWidth / CELL);
      if (columns.current.length !== count || columns.current[0]?.glyphs.length !== rows) {
        columns.current = Array.from({ length: count }, () => makeColumn(rows));
      }
      draw();
    };

    const advance = (seconds: number) => {
      for (const column of columns.current) {
        column.head += column.speed * seconds;
        if (Math.random() < seconds * 0.8) {
          column.glyphs[Math.floor(Math.random() * rows)] = glyph();
        }
        if (column.head - column.length > rows) {
          Object.assign(column, makeColumn(rows), { head: between(-rows * 0.4, 0) });
        }
      }
    };

    resize();
    window.addEventListener("resize", resize);

    let frame = 0;
    let previous = performance.now();
    const tick = (now: number) => {
      frame = requestAnimationFrame(tick);
      if (now - previous < FRAME_MS) return;
      // Browsers stop calling this in hidden tabs; don't jump ahead on return.
      advance(Math.min((now - previous) / 1000, 0.1));
      previous = now;
      draw();
    };
    if (running) frame = requestAnimationFrame(tick);

    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener("resize", resize);
    };
  }, [running]);

  return <canvas ref={ref} className="rain" aria-hidden="true" />;
}
