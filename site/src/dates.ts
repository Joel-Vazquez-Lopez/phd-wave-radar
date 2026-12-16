/** Calendar dates as "YYYY-MM-DD" strings, computed in UTC. */
const DAY = 864e5;

export const toDays = (iso: string): number => Math.floor(Date.parse(iso + "T00:00:00Z") / DAY);
export const fromDays = (n: number): string => new Date(n * DAY).toISOString().slice(0, 10);
export const addDays = (iso: string, n: number): string => fromDays(toDays(iso) + n);
export const yearOf = (iso: string): number => +iso.slice(0, 4);
export const isLeap = (y: number): boolean => (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0;

/** Same month and day in another year; Feb 29 becomes Feb 28 in non-leap years. */
export function inYear(iso: string, year: number): string {
  let md = iso.slice(5);
  if (md === "02-29" && !isLeap(year)) md = "02-28";
  return `${year}-${md}`;
}

export function fromDoy(year: number, doy: number): string {
  return fromDays(toDays(`${year}-01-01`) + doy - 1);
}
