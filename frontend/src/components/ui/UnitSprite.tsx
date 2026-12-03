/** Box size presets (the image keeps its proportions inside). */
const SIZE_CLASSES = {
  xs: "h-5 w-5",
  sm: "h-7 w-7",
  md: "h-10 w-10",
  lg: "h-14 w-14",
} as const;

interface UnitSpriteProps {
  /** Image URL (from `presentation/unitSprites`). */
  src: string;
  /** Accessible name (the unit type in Spanish). */
  alt: string;
  size?: keyof typeof SIZE_CLASSES;
  /** Draw it faded and in grays (for example, a destroyed machine). */
  muted?: boolean;
}

/**
 * Pixel art picture of a soldier or a machine.
 *
 * The sprite is fitted inside a square box without deforming it and drawn
 * with `image-rendering: pixelated`, so the pixel art stays sharp at any
 * size.
 *
 * @param props.src Image URL.
 * @param props.alt Accessible name.
 * @param props.size Box size preset (sm by default).
 * @param props.muted Gray and faded version.
 */
export function UnitSprite({ src, alt, size = "sm", muted = false }: UnitSpriteProps) {
  return (
    <img
      src={src}
      alt={alt}
      title={alt}
      loading="lazy"
      draggable={false}
      className={`unit-sprite ${SIZE_CLASSES[size]} ${muted ? "is-muted" : ""}`}
    />
  );
}
