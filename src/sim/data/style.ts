// Looks. Colours are free; better flooring is bought in upgrades.ts.

export type FloorKind = 'lino' | 'checker' | 'rosette' | 'wave' | 'terrazzo' | 'octagon' | 'marble' | 'cross';
export type WallKind = 'dado' | 'azulejo' | 'metro' | 'panel';
export type Pal = [string, string, string];

export interface FloorStyle {
  kind: FloorKind;
  name: string;
  /** Flooring tier needed. */
  tier: number;
  pals: Pal[];
}

export const FLOORS: FloorStyle[] = [
  { kind: 'lino', name: 'Lino', tier: 0, pals: [['#b7b594', '#a4a98b', '#6f745f'], ['#a9b3ad', '#97a49f', '#5f6d69'], ['#bfa58f', '#ae937d', '#75604f']] },
  { kind: 'checker', name: 'Checker', tier: 1, pals: [['#dfe3d2', '#3f7a68', '#a9b5a2'], ['#e8e4d6', '#2b2f36', '#a7a69c'], ['#f0dcc4', '#b5452f', '#c99a7d'], ['#dbe6ea', '#2f5f86', '#8fa9b8']] },
  { kind: 'octagon', name: 'Octagon', tier: 1, pals: [['#e6e6da', '#2c5f52', '#9fb0a2'], ['#efe2cf', '#7a3b2c', '#c0a58c'], ['#dfe7ea', '#27384a', '#93a5b0']] },
  { kind: 'cross', name: 'Cross and star', tier: 1, pals: [['#e2e5d6', '#2f8a78', '#e0a638'], ['#f1e3cf', '#c8553d', '#3f6f8a'], ['#dfe2e4', '#4a5568', '#c98a4b']] },
  { kind: 'terrazzo', name: 'Terrazzo', tier: 2, pals: [['#dfe2d8', '#4f8a78', '#c8713f'], ['#3b4a48', '#a7d0c0', '#e0a15a'], ['#efe0d8', '#b56a5a', '#54706e']] },
  { kind: 'rosette', name: 'Rosette', tier: 2, pals: [['#ecebdc', '#1f6f86', '#e8b52e'], ['#efe6da', '#2f6f5e', '#d2603a'], ['#e9e9ee', '#3a3f5c', '#b98a4a']] },
  { kind: 'wave', name: 'Wave', tier: 2, pals: [['#e9e8df', '#22282c', '#8e928e'], ['#e6ece6', '#2b6a5c', '#8fb0a3'], ['#f0e4d2', '#8a4a34', '#c3a184']] },
  { kind: 'marble', name: 'Marble', tier: 3, pals: [['#eef0ea', '#cdd6d0', '#7f918a'], ['#26302f', '#3b4a48', '#b9a06a'], ['#efe2da', '#dcc6ba', '#a06f5c']] },
];

export interface WallStyle {
  kind: WallKind;
  name: string;
  pals: Pal[];
}

export const WALLS: WallStyle[] = [
  { kind: 'dado', name: 'Half tile', pals: [['#cfdccb', '#8fb8a4', '#2f6f5e'], ['#e8dcc0', '#c98a5b', '#7a3b2c'], ['#d5dfe6', '#86a5bd', '#2f5f86'], ['#e6d3cf', '#c4837b', '#6e3a3f']] },
  { kind: 'metro', name: 'Metro tile', pals: [['#e8ece2', '#dfe6dc', '#3f7a68'], ['#e9e3d2', '#e0d6bd', '#a8542f'], ['#38484a', '#445758', '#d9a441']] },
  { kind: 'azulejo', name: 'Painted tile', pals: [['#eef0e6', '#1f6f86', '#e8b52e'], ['#f1ead8', '#2f7a5e', '#d2603a'], ['#eceef0', '#3a4f8a', '#8fb3d9']] },
  { kind: 'panel', name: 'Wood panel', pals: [['#d9c9a8', '#9a6a3f', '#5b3a24'], ['#cdd6c8', '#5f7a62', '#2b4a3a'], ['#d6cfc8', '#6e5a50', '#3a2f2c']] },
];

export const COUNTERS = ['#c8553d', '#2f7a66', '#2f5f86', '#d9a441', '#7a4a8a', '#5b6266', '#a86f38', '#d47a92'];
export const APRONS = ['#e4572e', '#2f7a66', '#2f6fc0', '#e0a638', '#b0477a', '#3a4048', '#f0eee4', '#7a5a3a'];
export const SIGNS = ['#e4572e', '#1f7a63', '#1f5fa8', '#a8327a', '#22282c', '#b5780f'];
