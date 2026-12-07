import type { ReactNode } from "react";

export function Figure({
  n,
  caption,
  children,
}: {
  n?: number;
  caption: string;
  children: ReactNode;
}) {
  return (
    <figure className="figure">
      <div className="figure__frame">{children}</div>
      <figcaption className="figure__cap">
        {n != null ? (
          <>
            <span className="figure__n">Figure {n}.</span> {caption}
          </>
        ) : (
          caption
        )}
      </figcaption>
    </figure>
  );
}
