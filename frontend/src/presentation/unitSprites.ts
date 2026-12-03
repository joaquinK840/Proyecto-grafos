import artilleryImage from "../assets/units/artillero.png";
import truckImage from "../assets/units/camion.png";
import sniperImage from "../assets/units/francotirador.png";
import infantryImage from "../assets/units/infanteria.png";
import robotImage from "../assets/units/soldado_robot.png";
import tankImage from "../assets/units/tanque.png";
import type { EnemyUnitState, SoldierType } from "../types/simulation";

/** Enemy machine kinds. */
export type EnemyType = EnemyUnitState["type"];

/**
 * Pixel art sprite of every soldier specialty. This module is the only
 * place that knows the image files; Vite hashes and serves them.
 */
export const SOLDIER_SPRITES: Record<SoldierType, string> = {
  infantry: infantryImage,
  sniper: sniperImage,
  artillery: artilleryImage,
};

/** Pixel art sprite of every enemy machine. */
export const ENEMY_SPRITES: Record<EnemyType, string> = {
  tank: tankImage,
  truck: truckImage,
  robot: robotImage,
};

/** Small helicopter silhouette used by the shared simulation canvas. */
export const HELICOPTER_SPRITE = `data:image/svg+xml,${encodeURIComponent(
  '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><path fill="#e0f2fe" d="M8 29h20l8-10h8l6 10h8a4 4 0 0 1 0 8H40l-6 7h-7l2-7H8a4 4 0 0 1 0-8Zm24 8-2 10h-5l1-10Zm-5-20h26v3H27Zm12-4h3v4h-3ZM7 23h50v2H7Z"/></svg>',
)}`

/** Machines from strongest to weakest, to pick the one that represents the convoy. */
const STRENGTH_ORDER: EnemyType[] = ["tank", "truck", "robot"];

/**
 * Sprite that represents the convoy on the plane: its strongest living
 * machine, so the user recognizes at a glance what is still coming.
 *
 * @param units Machines of the convoy.
 * @returns Sprite of the strongest living type, or undefined if none lives.
 */
export function convoySprite(units: EnemyUnitState[]): string | undefined {
  const alive = new Set(units.filter((unit) => unit.alive).map((unit) => unit.type));
  const leader = STRENGTH_ORDER.find((type) => alive.has(type));
  return leader ? ENEMY_SPRITES[leader] : undefined;
}
