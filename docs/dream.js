// Turns the words of a dream into a moving pixel picture. Same dream, same picture.
const INK = { k: '#1a1626', w: '#fff8ea', g: '#8f93a8', G: '#565a72', r: '#d9483b', R: '#8f2733', o: '#ee9a3a', y: '#ffd95a',
  n: '#8a5a36', N: '#563420', l: '#7cc05a', L: '#3f7d48', b: '#5fa8dc', B: '#2f5f9e', p: '#f0a3b6', v: '#9a6cc4', s: '#eab98f' };

export const THINGS = {
  cat: ['o.......o...', 'oo.....oo...', 'ooooooooo...', 'okoooookoo..', 'oooppoooo...', '.wwwwwwwo..o', '..ooooooooo.', '..oooooooo..', '..oooooooo..', '..o.o..o.o..', '..w.w..w.w..'],
  cake: ['.....rr.....', '.....rr.....', '..wwwwwwww..', '.wwwwwwwwww.', '.wpwwpwwpww.', '.nnnnnnnnnn.', '.nnNnnnNnnn.', '.wwwwwwwwww.', '.nnnnnnnnnn.', '.nNnnnNnnnn.', 'gggggggggggg'],
  cup: ['...w...w....', '....w...w...', '...w...w....', '............', '.wwwwwwwww..', '.wNNNNNNNwww', '.wwwwwwwww.w', '.wwwwwwwww.w', '.wwwwwwwwww.', '..wwwwwww...', 'gggggggggggg'],
  key: ['..yyyy......', '.yy..yy.....', '.y....y.....', '.yy..yyyyyyy', '..yyyy.y.y.y', '.......y.y..'],
  clock: ['...kkkkkk...', '..kwwkwwwk..', '.kwwwkwwwwk.', 'kwwwwkwwwwwk', 'kwwwwkwwwwwk', 'kkwwwkkkkwkk', 'kwwwwwwwwwwk', 'kwwwwwwwwwwk', '.kwwwwwwwwk.', '..kwwkwwwk..', '...kkkkkk...'],
  flower: ['..w..w..w...', '..ww.w.ww...', '...wwwww....', '..wwwyww....', '.wwwyyyww...', '...wwyww....', '..ww.L.ww...', '.....L......', '..ll.L......', '...llL.ll...', '.....Lll....', '.....L......'],
  person: ['....NNNN....', '...NNNNNN...', '...NssssN...', '...skssks...', '...ssssss...', '....ssss....', '..vvvvvvvv..', '.svvvvvvvvs.', '.s.vvvvvv.s.', '...vvvvvv...', '...BB..BB...', '...BB..BB...', '...kk..kk...'],
  phone: ['kkkkkkk', 'kbbbbbk', 'kbwbbbk', 'kbbbbbk', 'kbbbbbk', 'kbbbbbk', 'kbbbbbk', 'kkkgkkk'],
  truck: ['rrrrrrrrr.....', 'ryryryryr.....', 'rrrrrrrrr.bbb.', 'rrrrrrrrr.bbbb', 'rlrlrlrlr.oooo', 'rrrrrrrrroooooo', 'GGGGGGGGGGGGGGG', '.kkk.....kkk...', '.kgk.....kgk...', '.kkk.....kkk...'],
  door: ['.nnnnnnn.', 'nnnnnnnnn', 'nNNNNNNNn', 'nNnnnnnNn', 'nNnnnnnNn', 'nNNNNNNNn', 'nnnnnnnyn', 'nNNNNNNNn', 'nNnnnnnNn', 'nNnnnnnNn', 'nNnnnnnNn', 'nNNNNNNNn', 'nnnnnnnnn'],
  moon: ['....yyyy....', '..yyyyyyyy..', '.yyyoyyyyyy.', '.yyyyyyyoyy.', 'yyyyyyyyyyyy', 'yyoyyyyyyyyy', 'yyyyyyoyyyyy', 'yyyyyyyyyyoy', '.yyoyyyyyyy.', '.yyyyyyoyyy.', '..yyyyyyyy..', '....yyyy....'],
  bird: ['.....bbb....', '....bbbkb...', 'BB..bbbbboo.', '.BBBbbbbb...', '..BBBBbbb...', '...bbbbw....', '.....o.o....'],
  house: ['......rr......', '....rrrrrr....', '..rrrrrrrrrr..', 'rrrrrrrrrrrrrr', '.wwwwwwwwwwww.', '.wyywwwwwyyww.', '.wyywnnnwyyww.', '.wwwwnnnwwwww.', '.wwwwnynwwwww.', '.wwwwnnnwwwww.'],
  tree: ['....llll....', '..llllllll..', '.lllLllllll.', 'llllllllLlll', 'lLllllllllll', '.llllLlllll.', '..LLLLLLLL..', '.....nn.....', '.....nn.....', '....nnnn....'],
  book: ['.rrrrr.rrrrr.', 'rwwwwwrwwwwwr', 'rwggwwrwggwwr', 'rwwwwwrwwwwwr', 'rwgggwrwgggwr', 'rwwwwwrwwwwwr', 'rwggwwrwggwwr', 'rrrrrrrrrrrrr'],
  coin: ['..yyyy..', '.yooooy.', 'yoyyyyoy', 'yoyooyoy', 'yoyooyoy', 'yoyyyyoy', '.yooooy.', '..yyyy..'],
  lamp: ['...yyyyyy...', '..yyyyyyyy..', '.yyyyyyyyyy.', '.oooooooooo.', '.....GG.....', '.....GG.....', '.....GG.....', '.....GG.....', '...GGGGGG...'],
  fridge: ['wwwwwwwww', 'wggggggww', 'wwwwwwwGw', 'wwwwwwwGw', 'ggggggggg', 'wwwwwwwGw', 'wwwwwwwGw', 'wwwwwwwGw', 'wwwwwwwww', 'wwrwwwwww', 'wwwwwwwww', 'wwwwwwwww', '.k.....k.'],
  bus: ['.oooooooooooo.', 'obbobbobbobbbo', 'obbobbobbobbbo', 'oooooooooooooo', 'wwwwwwwwwwwwww', 'ooooooooooooyo', 'oooooooooooooo', '.kkk......kkk.', '.kgk......kgk.', '.kkk......kkk.'],
  umbrella: ['.....rr.....', '...rrrrrr...', '..rrRrrRrr..', '.rrrRrrRrrr.', 'rrrRrrrrRrrr', 'r..r.kk.r..r', '.....kk.....', '.....kk.....', '.....kk.....', '.....kk.k...', '......kk....'],
  chair: ['nn......', 'nn......', 'nn......', 'nn......', 'nnnnnnnn', 'nnnnnnnn', 'NN....NN', 'NN....NN', 'NN....NN'],
  plate: ['....wwwwww....', '..wwwwwwwwww..', '.wwwggggggwww.', 'wwwgwwwwwwgwww', '.wwwggggggwww.', '..wwwwwwwwww..', '....gggggg....'],
  bell: ['.....yy.....', '....yyyy....', '...yyyyyy...', '...ywyyyy...', '..yywyyyyy..', '..yyyyyyyy..', '..yyyyyyyy..', '.yyyyyyyyyy.', '.oooooooooo.', '.....GG.....'],
  frog: ['..ll....ll..', '.lkll..llkl.', '.llllllllll.', 'llllllllllll', 'lLLLLLLLLLLl', '.llllllllll.', 'll.llllll.ll', 'LLL.L..L.LLL'],
};

export const MOODS = {
  calm: { sky: ['#14264a', '#23507a', '#4d8ea3', '#a7d3c4'], land: ['#1f4a52', '#143640'] },
  strange: { sky: ['#2c1450', '#6a2f82', '#b9528a', '#f3b39c'], land: ['#54285f', '#351846'] },
  happy: { sky: ['#2f5da0', '#5f9bcf', '#f6bf6b', '#ffe7ab'], land: ['#4f8a52', '#2f6146'] },
  scary: { sky: ['#0c0914', '#2b1023', '#5e1c2e', '#a8433d'], land: ['#2a1622', '#150b14'] },
};

export const W = 256, H = 144;

function dice(text) {                       // the same words always give the same numbers
  let h = 2166136261;
  for (const c of text) h = Math.imul(h ^ c.codePointAt(0), 16777619);
  return () => { h = Math.imul(h ^ (h >>> 15), 2246822507); h = Math.imul(h ^ (h >>> 13), 3266489909); return ((h ^= h >>> 16) >>> 0) / 4294967296; };
}

const drawn = new Map();
function sprite(name) {
  if (!drawn.has(name)) {
    const rows = THINGS[name], c = document.createElement('canvas');
    c.width = Math.max(...rows.map(r => r.length)); c.height = rows.length;
    const g = c.getContext('2d');
    rows.forEach((row, y) => [...row].forEach((ch, x) => { if (INK[ch]) { g.fillStyle = INK[ch]; g.fillRect(x, y, 1, 1); } }));
    drawn.set(name, c);
  }
  return drawn.get(name);
}

function hills(g, color, base, size, step, shift, roll) {
  g.fillStyle = color;
  for (let x = 0; x < W; x += step) {
    const h = base + Math.round((Math.sin((x + shift) / 31 + roll) + Math.sin((x + shift) / 13 + roll * 3)) * size / 4) * 2;
    g.fillRect(x, H - h, step, h);
  }
}

const PLACES = {
  mountains(g, m, t, a) {
    g.fillStyle = m.land[0];
    for (let i = -1; i < 6; i++) {
      const cx = i * 56 + a * 40, top = 34 + ((i * 37 + a * 90) % 34 + 34) % 34;
      for (let y = 0; y < H - top; y += 2) { g.fillStyle = y < 14 ? '#fff8ea' : m.land[0]; g.fillRect(Math.round(cx - y * .55), top + y, Math.round(y * 1.1) + 2, 2); }
    }
    hills(g, m.land[1], 26, 8, 4, 0, a);
  },
  river(g, m, t, a) {
    hills(g, m.land[0], 58, 14, 4, 0, a); hills(g, m.land[1], 46, 8, 4, 30, a);
    for (let y = H - 40; y < H; y += 4) { g.fillStyle = (y / 4) % 2 ? '#3f7fb5' : '#5fa8dc'; g.fillRect(0, y, W, 4); }
    g.fillStyle = '#c4e6f5';
    for (let i = 0; i < 26; i++) g.fillRect(((i * 47 + t * (10 + i % 5 * 4)) % (W + 20)) - 10, H - 38 + (i * 13 % 36), 9, 1);
  },
  sky(g, m, t) {
    g.fillStyle = '#fff8ea';
    for (let i = 0; i < 7; i++) {
      const x = ((i * 61 + t * (3 + i % 3 * 2)) % (W + 70)) - 50, y = 22 + (i * 41 % 104);
      g.globalAlpha = .85; g.fillRect(x, y, 44, 6); g.fillRect(x + 8, y - 5, 24, 6); g.fillRect(x + 14, y - 9, 11, 5);
    }
    g.globalAlpha = 1;
  },
  forest(g, m, t, a) {
    for (let i = 0; i < 16; i++) {
      const x = i * 18 + (i * 7 % 9) - 10, w = 6 + i % 3 * 3;
      g.fillStyle = i % 2 ? m.land[1] : m.land[0]; g.fillRect(x, 0, w, H);
      g.fillRect(x - 12, 0, w + 24, 16 + (i * 11 % 18));
    }
    hills(g, m.land[1], 22, 6, 4, 0, a);
  },
  street(g, m, t, a) {
    for (let i = 0; i < 8; i++) {
      const h = 46 + (i * 29 + a * 60) % 42, x = i * 34 - 6;
      g.fillStyle = i % 2 ? m.land[0] : m.land[1]; g.fillRect(x, H - 26 - h, 34, h);
      for (let wy = 0; wy < h - 14; wy += 12) for (let wx = 0; wx < 2; wx++) {
        g.fillStyle = (i * 7 + wy + wx * 5 + Math.floor(t / 2 + i)) % 5 < 2 ? '#ffd95a' : 'rgba(0,0,0,.25)';
        g.fillRect(x + 6 + wx * 14, H - 20 - h + wy, 7, 6);
      }
    }
    g.fillStyle = '#3a3550'; g.fillRect(0, H - 26, W, 26); g.fillStyle = '#e8d9a0';
    for (let x = 0; x < W; x += 28) g.fillRect(x, H - 13, 14, 2);
  },
  room(g, m, t, wall, floor) {
    g.fillStyle = wall; g.fillRect(0, 0, W, H - 34); g.fillStyle = 'rgba(0,0,0,.10)';
    for (let x = 0; x < W; x += 24) g.fillRect(x, 0, 12, H - 34);
    g.fillStyle = floor; g.fillRect(0, H - 34, W, 34); g.fillStyle = 'rgba(0,0,0,.18)';
    for (let y = H - 34; y < H; y += 9) g.fillRect(0, y, W, 1);
    const x0 = 150, y0 = 16;
    m.sky.forEach((c, i) => { g.fillStyle = c; g.fillRect(x0, y0 + i * 13, 72, 13); });
    g.fillStyle = '#fff8ea'; g.fillRect(x0 - 3, y0 - 3, 78, 3); g.fillRect(x0 - 3, y0 + 52, 78, 4); g.fillRect(x0 - 3, y0, 3, 52); g.fillRect(x0 + 72, y0, 3, 52); g.fillRect(x0 + 35, y0, 2, 52);
  },
  kitchen(g, m, t) {
    PLACES.room(g, m, t, m.land[0], '#8a5a36');
    g.fillStyle = '#fff8ea'; g.fillRect(12, 72, 92, 5); g.fillStyle = '#d3c7b2'; g.fillRect(14, 77, 88, 33);
    g.fillStyle = '#1a1626'; g.fillRect(58, 82, 34, 22); g.fillStyle = Math.sin(t * 5) > 0 ? '#ee9a3a' : '#ffd95a'; g.fillRect(63, 92, 24, 8);
  },
  bedroom(g, m, t) {
    PLACES.room(g, m, t, m.land[0], '#563420');
    g.fillStyle = '#8a5a36'; g.fillRect(10, 70, 6, 42); g.fillStyle = '#fff8ea'; g.fillRect(16, 84, 30, 10);
    g.fillStyle = '#d9483b'; g.fillRect(16, 92 + Math.round(Math.sin(t * 1.6)), 92, 18); g.fillStyle = '#8a5a36'; g.fillRect(12, 108, 100, 5);
  },
  cafe(g, m, t) {
    PLACES.room(g, m, t, '#e8b93f', '#7a4b2c');
    g.fillStyle = '#563420'; for (const x of [22, 74]) { g.fillRect(x, 92, 34, 4); g.fillRect(x + 15, 96, 4, 20); }
    g.fillStyle = '#1a1626'; g.fillRect(24, 22, 58, 34); g.fillStyle = '#ffd95a'; g.fillRect(44, 30, 14, 14); g.fillStyle = '#1a1626'; g.fillRect(50, 28, 10, 12);
  },
};

// Every thing gets one strange way to behave.
const WAYS = {
  drift: (g, s, o, t) => put(g, s, o.x + Math.sin(t * .5 + o.a * 9) * 22, o.y + Math.sin(t * .9 + o.a * 5) * 10, 2, Math.sin(t * .6 + o.a) * .25),
  walk: (g, s, o, t) => put(g, s, ((o.x + t * 16) % (W + 70)) - 35, 112 - Math.abs(Math.sin(t * 5)) * 5, 2.4, Math.sin(t * 5) * .08),
  giant: (g, s, o, t) => put(g, s, o.x * .6 + 50, 82 + Math.sin(t * .7) * 5, 6 + Math.sin(t * .8) * .5, Math.sin(t * .3) * .06),
  rain: (g, s, o, t) => { for (let i = 0; i < 12; i++) put(g, s, (i * 23 + o.a * 60) % W, ((i * 37 + t * (18 + i % 4 * 5)) % (H + 40)) - 20, 1, t * .8 + i); },
  orbit: (g, s, o, t) => { for (let i = 0; i < 5; i++) { const a = t * .7 + i * Math.PI * 2 / 5; put(g, s, 128 + Math.cos(a) * 88, 66 + Math.sin(a) * 38, 1.4, a); } },
  fall: (g, s, o, t) => put(g, s, o.x, 42 + Math.sin(t * .8) * 16, 2.4, Math.PI + Math.sin(t) * .2),
  melt: (g, s, o, t) => {
    const k = 3.4, x0 = o.x - s.width * k / 2, y0 = 58 - s.height * k / 2;
    for (let c = 0; c < s.width; c++) { const d = (1 + Math.sin(t * .9 + c * .8 + o.a * 6)) * 7; g.drawImage(s, c, 0, 1, s.height, Math.round(x0 + c * k), Math.round(y0), Math.ceil(k), Math.round(s.height * k + d)); }
  },
};

function put(g, s, x, y, size, turn) {
  g.save(); g.translate(Math.round(x), Math.round(y)); g.rotate(turn);
  g.drawImage(s, -s.width * size / 2, -s.height * size / 2, s.width * size, s.height * size); g.restore();
}

export function scene(dream) {
  const roll = dice(dream.title + dream.story), mood = MOODS[dream.mood] || MOODS.calm, a = roll();
  const names = [...new Set(dream.things)].filter(n => THINGS[n]).slice(0, 5);
  const ways = ['giant', 'walk', 'orbit', 'drift', 'rain', 'melt', 'fall'];
  const back = ['giant', 'rain', 'orbit', 'melt', 'fall', 'drift', 'walk'];
  const first = Math.floor(roll() * 4);
  const cast = names.map((name, i) => {
    const way = i === 0 ? ['giant', 'melt', 'drift', 'giant'][first] : ways.splice(ways.findIndex(w => w !== 'giant' && (roll() < .5 || w === 'fall')), 1)[0];
    return { name, way, x: 40 + ((i * 97 + a * 160) % 180), y: 40 + roll() * 50, a: roll() };
  }).sort((p, q) => back.indexOf(p.way) - back.indexOf(q.way));
  return (g, t) => {
    g.imageSmoothingEnabled = false;
    mood.sky.forEach((c, i) => { g.fillStyle = c; g.fillRect(0, i * 36, W, 36); });
    if (dream.mood !== 'happy') { g.fillStyle = '#fff8ea'; for (let i = 0; i < 40; i++) if (Math.sin(t * 1.5 + i * 2.1) > -.4) g.fillRect(i * 71 % W, i * 43 % 80, 1, 1); }
    (PLACES[dream.place] || PLACES.sky)(g, mood, t, a);
    for (const o of cast) WAYS[o.way](g, sprite(o.name), o, t);
    if (dream.mood === 'scary') { g.fillStyle = `rgba(12,9,20,${.25 + .15 * Math.sin(t * 2)})`; g.fillRect(0, 0, W, H); }
  };
}

// The picture bends a little, like things do in dreams. `wake` from 0 to 1 pulls it apart.
export function paint(out, buffer, draw, t, wake = 0) {
  const b = buffer.getContext('2d'), g = out.getContext('2d');
  draw(b, t);
  g.imageSmoothingEnabled = false; g.clearRect(0, 0, W, H);
  for (let y = 0; y < H; y += 2) {
    const bend = Math.sin(y / 17 + t * 1.1) * 1.2 + Math.sin(y / 5 + t * 9) * 60 * wake;
    g.drawImage(buffer, 0, y, W, 2, Math.round(bend) - 3, y, W + 6, 2);
  }
}
