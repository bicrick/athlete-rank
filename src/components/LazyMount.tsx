import { useEffect, useRef, useState, type ReactNode } from "react";

/** Mount children once the sentinel enters (or nearly enters) the viewport. */
export function LazyMount({
  children,
  rootMargin = "240px 0px",
  fallback = <p className="muted figure-loading">Loading figure…</p>,
}: {
  children: ReactNode;
  rootMargin?: string;
  fallback?: ReactNode;
}) {
  const ref = useRef<HTMLDivElement>(null);
  const [show, setShow] = useState(false);

  useEffect(() => {
    const el = ref.current;
    if (!el || show) return;
    if (typeof IntersectionObserver === "undefined") {
      setShow(true);
      return;
    }
    const io = new IntersectionObserver(
      (entries) => {
        if (entries.some((e) => e.isIntersecting)) {
          setShow(true);
          io.disconnect();
        }
      },
      { rootMargin },
    );
    io.observe(el);
    return () => io.disconnect();
  }, [rootMargin, show]);

  return <div ref={ref}>{show ? children : fallback}</div>;
}
