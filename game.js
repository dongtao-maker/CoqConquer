/* Coq et Conquer — édition mobile.
   A small touch RTS built from the Coq et Conquer sprites and sounds: Đông Tảo chickens against the
   Rodent League. Plain JavaScript, no libraries; runs in a browser, an Android WebView or as an iPhone
   home-screen web app. */
'use strict';

// ---------------------------------------------------------------- constants & definitions
const CELL = 24, MW = 64, MH = 64, STEP = 1 / 30;
const TEAM_RGB = [[70, 140, 255], [235, 60, 200]];
// damage multipliers per weapon class against armour
const VS = {
  small:  { none: 1, light: .55, heavy: .22, bldg: .25 },
  melee:  { none: 1, light: .5, heavy: .3, bldg: .4 },
  cannon: { none: .35, light: .9, heavy: 1, bldg: .75 },
  arc:    { none: 1, light: .8, heavy: .55, bldg: 1 },
  egg:    { none: .7, light: 1, heavy: .9, bldg: .9 },
  stomp:  { none: .45, light: 1.1, heavy: .8, bldg: .5 },
  bomb:   { none: .6, light: .9, heavy: .8, bldg: 1.4 },
  aa:     { none: .1, light: 1, heavy: .6, bldg: .1, air: 1 },
};
// u: unit, b: building. Ranges and sight in cells, speed in cells per second, times in seconds.
const DEFS = {
  // ---- Đông Tảo units
  dt_chick:      { fac: 'dt', kind: 'inf', name: 'Poussin', hp: 55, armor: 'none', speed: 1.9, cost: 60, time: 4, from: 'barr',
                   range: 1.3, dmg: 7, rof: .55, wc: 'melee', detect: true, sight: 5, voice: 'chick', snd: 'peck', desc: 'Pas cher et rapide, il picore en bande.' },
  dt_chicken:    { fac: 'dt', kind: 'inf', name: 'Poulet Đông Tảo', hp: 130, armor: 'none', speed: 1.3, cost: 100, time: 5, from: 'barr',
                   range: 4, dmg: 11, rof: .8, wc: 'small', sight: 6, voice: 'chicken', snd: 'kick', proj: 'dt_dropping', desc: 'Fantassin de base. Fort contre l\'infanterie.' },
  dt_grenadier:  { fac: 'dt', kind: 'inf', name: 'Coq grenadier', hp: 110, armor: 'none', speed: 1.2, cost: 180, time: 7, from: 'barr', req: 'proc',
                   range: 5, dmg: 42, rof: 2.2, wc: 'egg', splash: .8, arc: true, sight: 6, voice: 'chicken', snd: 'eggthrow', hit: 'eggsplat', proj: 'dt_grenade', desc: 'Lance des œufs bouillis. Fort contre les véhicules.' },
  dt_scooter:    { fac: 'dt', kind: 'veh', name: 'Scooter de Hanoï', hp: 230, armor: 'light', speed: 3.2, cost: 320, time: 8, from: 'weap',
                   range: 4.5, dmg: 9, rof: .3, wc: 'small', sight: 7, voice: 'dtveh', snd: 'scootmg', desc: 'Très rapide, mitraille l\'infanterie.' },
  dt_tractor:    { fac: 'dt', kind: 'veh', name: 'Tracteur blindé', hp: 650, armor: 'heavy', speed: 1.4, cost: 700, time: 12, from: 'weap', turret: true,
                   range: 5, dmg: 62, rof: 1.8, wc: 'cannon', sight: 6, voice: 'dtveh', snd: 'tractgun', desc: 'Char solide. Fort contre les véhicules.' },
  dt_eggcatapult:{ fac: 'dt', kind: 'veh', name: 'Catapulte à œufs', hp: 220, armor: 'light', speed: 1.2, cost: 800, time: 13, from: 'weap', req: 'tech',
                   range: 10, minRange: 3, dmg: 95, rof: 4, wc: 'arc', splash: 1.4, arc: true, sight: 7, voice: 'dtveh', snd: 'catapult', hit: 'eggsplat', proj: 'dt_grenade', projScale: 2, desc: 'Artillerie à longue portée. Fragile de près.' },
  dt_ricetruck:  { fac: 'dt', kind: 'veh', name: 'Camion rizière', hp: 1000, armor: 'heavy', speed: 1.15, cost: 1250, time: 18, from: 'weap', req: 'radar',
                   range: 5.5, dmg: 95, rof: 2.2, wc: 'cannon', cargo: 5, sight: 6, voice: 'dtveh', snd: 'bigcannon', desc: 'Blindé lourd qui transporte 5 fantassins (touche le camion avec des fantassins choisis).' },
  dt_motherhen:  { fac: 'dt', kind: 'inf', name: 'Mère poule', hp: 100, armor: 'none', speed: 1.3, cost: 250, time: 7, from: 'barr',
                   heal: 9, sight: 6, voice: 'chicken', desc: 'Soigne l\'infanterie proche. Sans arme.' },
  dt_farmer:     { fac: 'dt', kind: 'inf', name: 'Fermier', hp: 80, armor: 'none', speed: 1.4, cost: 400, time: 8, from: 'barr',
                   eng: true, sight: 5, voice: 'chicken', desc: 'Envoie-le sur un bâtiment ennemi pour le capturer, ou sur un des tiens pour le réparer.' },
  dt_dragonrooster:{ fac: 'dt', kind: 'inf', name: 'Coq dragon', hp: 280, armor: 'none', speed: 1.6, cost: 600, time: 10, from: 'barr', req: 'tech',
                   range: 1.4, dmg: 75, rof: 1.2, wc: 'stomp', sight: 6, voice: 'chicken', snd: 'kick', desc: 'Coq d\'élite qui piétine les véhicules.' },
  dt_schweppes:  { fac: 'dt', kind: 'inf', name: 'Schweppes', hp: 900, armor: 'none', speed: 1.3, cost: 1500, time: 20, from: 'barr', req: 'radar', hero: true,
                   range: 2.5, dmg: 45, rof: 1.8, wc: 'small', splash: 1.5, regen: 6, sight: 7, voice: 'chicken', snd: 'peck', desc: 'HÉROS. Une dinde majestueuse : son glouglou renverse l\'infanterie. Se soigne toute seule. Une seule à la fois.' },
  dt_dongtaorhlelas:{ fac: 'dt', kind: 'inf', name: 'Dong TaoRhlélas', hp: 1400, armor: 'none', speed: 1.4, cost: 2000, time: 25, from: 'barr', req: 'tech', hero: true,
                   range: 2, dmg: 60, rof: 1.4, wc: 'small', splash: 1.6, aa: true, aura: 'dmg', sight: 8, voice: 'chicken', snd: 'kick', desc: 'HÉROS. Le doyen légendaire : tape du pied, picore les avions, et ses poulets proches frappent 15 % plus fort. Un seul à la fois.' },
  dt_firecrackerlauncher:{ fac: 'dt', kind: 'veh', name: 'Lance-pétards', hp: 320, armor: 'light', speed: 1.8, cost: 600, time: 10, from: 'weap', req: 'radar',
                   range: 6, dmg: 16, rof: .6, wc: 'small', aa: true, sight: 7, voice: 'dtveh', snd: 'crackers', desc: 'Fusées-pétards contre les avions et l\'infanterie.' },
  dt_criminal:   { fac: 'dt', kind: 'veh', name: 'Criminal Dong Tao', hp: 2200, armor: 'heavy', speed: .8, cost: 2600, time: 30, from: 'weap', req: 'tech', turret: true,
                   range: 6, dmg: 115, rof: 2, wc: 'cannon', aa: true, regen: 4, sight: 7, voice: 'dtveh', snd: 'bigcannon', desc: 'Char géant à double canon et roquettes. Se répare tout seul.' },
  dt_mcv:        { fac: 'dt', kind: 'veh', name: 'Charrette du chef', hp: 1000, armor: 'heavy', speed: 1, cost: 2500, time: 25, from: 'weap', req: 'proc', mcv: 'dt_fact',
                   sight: 5, voice: 'dtveh', desc: 'Se déploie en Cour de ferme pour fonder une nouvelle base (bouton Déployer).' },
  dt_kite:       { fac: 'dt', kind: 'air', name: 'Cerf-volant de guet', hp: 140, armor: 'light', speed: 3.5, cost: 350, time: 8, from: 'air',
                   sight: 10, voice: 'dtveh', desc: 'Éclaireur volant sans arme : voit très loin.' },
  dt_chickcopter:{ fac: 'dt', kind: 'air', name: 'Poulicoptère', hp: 520, armor: 'light', speed: 2.6, cost: 1400, time: 16, from: 'air',
                   range: 1.6, dmg: 50, rof: 1.4, wc: 'egg', splash: 1, arc: true, sight: 7, voice: 'dtveh', snd: 'eggthrow', hit: 'eggsplat', proj: 'dt_grenade', desc: 'Hélicoptère en bambou avec 4 coqs grenadiers qui lâchent des œufs.' },
  dt_chickcannon:{ fac: 'dt', kind: 'veh', name: 'Canon à poulets', hp: 320, armor: 'light', speed: .9, cost: 1100, time: 16, from: 'air',
                   range: 40, minRange: 6, dmg: 170, rof: 9, wc: 'arc', splash: 1.8, arc: true, sight: 6, voice: 'dtveh', snd: 'catapult', hit: 'eggsplat', proj: 'dt_plucked', projScale: 2, desc: 'Propulse un poulet déplumé sur n\'importe quel ennemi visible de la carte.' },
  dt_harv:       { fac: 'dt', kind: 'veh', name: 'Charrette à buffle', hp: 650, armor: 'heavy', speed: 1.2, cost: 900, time: 12, from: 'weap', harv: true,
                   sight: 4, voice: 'dtveh', desc: 'Ramasse le riz et le rapporte au grenier.' },
  // ---- Rodent units
  rd_scout:      { fac: 'rd', kind: 'inf', name: 'Écureuil éclaireur', hp: 60, armor: 'none', speed: 2.2, cost: 70, time: 4, from: 'barr',
                   range: 3.5, dmg: 6, rof: .45, wc: 'small', sight: 7, voice: 'squirrel', snd: 'acorns', proj: 'rd_hazelnut', desc: 'Rapide et pas cher.' },
  rd_guard:      { fac: 'rd', kind: 'inf', name: 'Marmotte de garde', hp: 150, armor: 'none', speed: 1.2, cost: 100, time: 5, from: 'barr',
                   range: 4, dmg: 12, rof: .85, wc: 'small', burrow: true, sight: 6, voice: 'marmot', snd: 'sling', proj: 'rd_hazelnut', desc: 'Fantassin de base, solide. Fort contre l\'infanterie.' },
  rd_acorn:      { fac: 'rd', kind: 'inf', name: 'Lanceur de glands', hp: 95, armor: 'none', speed: 1.5, cost: 170, time: 7, from: 'barr', req: 'proc',
                   range: 5, dmg: 38, rof: 2, wc: 'egg', splash: .7, arc: true, aa: true, sight: 6, voice: 'squirrel', snd: 'nutspit', hit: 'walnut', proj: 'rd_hazelnut', projScale: 1.6, desc: 'Gros glands. Fort contre les véhicules.' },
  rd_ram:        { fac: 'rd', kind: 'veh', name: 'Tronc-bélier', hp: 300, armor: 'light', speed: 2.6, cost: 340, time: 8, from: 'weap',
                   range: 4.5, dmg: 10, rof: .35, wc: 'small', cargo: 5, sight: 7, voice: 'rdveh', snd: 'acorns', desc: 'Rapide, arrose l\'infanterie de glands et transporte 5 fantassins.' },
  rd_stump:      { fac: 'rd', kind: 'veh', name: 'Souche blindée', hp: 600, armor: 'heavy', speed: 1.5, cost: 680, time: 12, from: 'weap', turret: true,
                   range: 5, dmg: 58, rof: 1.7, wc: 'cannon', sight: 6, voice: 'rdveh', snd: 'tractgun', desc: 'Char rapide pour sa taille. Fort contre les véhicules.' },
  rd_conecatapult:{ fac: 'rd', kind: 'veh', name: 'Catapulte à pommes de pin', hp: 220, armor: 'light', speed: 1.2, cost: 820, time: 13, from: 'weap', req: 'tech',
                   range: 10, minRange: 3, dmg: 100, rof: 4.2, wc: 'arc', splash: 1.5, arc: true, sight: 7, voice: 'rdveh', snd: 'catapult', hit: 'coconut', proj: 'rd_hazelnut', projScale: 2.4, desc: 'Artillerie à longue portée. Fragile de près.' },
  rd_woodtank:   { fac: 'rd', kind: 'veh', name: 'Char-Écureuil géant', hp: 1100, armor: 'heavy', speed: 1, cost: 1350, time: 19, from: 'weap', turret: true, req: 'radar',
                   range: 5.5, dmg: 100, rof: 2.3, wc: 'cannon', sight: 6, voice: 'rdveh', snd: 'bigcannon', desc: 'Énorme char en bois. Lent mais redoutable.' },
  rd_herbalist:  { fac: 'rd', kind: 'inf', name: 'Marmotte herboriste', hp: 100, armor: 'none', speed: 1.2, cost: 250, time: 7, from: 'barr',
                   heal: 9, sight: 6, voice: 'marmot', desc: 'Soigne l\'infanterie proche avec des herbes de montagne. Sans arme.' },
  rd_sapper:     { fac: 'rd', kind: 'inf', name: 'Marmotte sapeuse', hp: 80, armor: 'none', speed: 1.3, cost: 400, time: 8, from: 'barr',
                   eng: true, sight: 5, voice: 'marmot', desc: 'Envoie-la sur un bâtiment ennemi pour le capturer, ou sur un des tiens pour le réparer.' },
  rd_driller:    { fac: 'rd', kind: 'inf', name: 'Marmotte foreuse', hp: 170, armor: 'none', speed: 1.4, cost: 600, time: 10, from: 'barr', req: 'tech',
                   range: 1.3, dmg: 85, rof: 1.5, wc: 'stomp', stealth: true, sight: 6, voice: 'marmot', snd: 'walnut', desc: 'Creuse sous terre, invisible, et surgit sous les véhicules.' },
  rd_greatwhistler:{ fac: 'rd', kind: 'inf', name: 'Le Grand Siffleur', hp: 1300, armor: 'none', speed: 1.3, cost: 2000, time: 25, from: 'barr', req: 'tech', hero: true,
                   range: 3, dmg: 35, rof: 1.2, wc: 'small', splash: 2, slow: true, aura: 'speed', detect: true, sight: 8, voice: 'marmot', snd: 'alarm', desc: 'HÉROS. La marmotte géante : son sifflet ralentit les ennemis, les rongeurs proches courent plus vite. Repère les unités cachées. Un seul à la fois.' },
  rd_mcv:        { fac: 'rd', kind: 'veh', name: 'Grand Sapin roulant', hp: 1000, armor: 'heavy', speed: 1, cost: 2500, time: 25, from: 'weap', req: 'proc', mcv: 'rd_fact',
                   sight: 5, voice: 'rdveh', desc: 'Se déploie en Grand Sapin pour fonder une nouvelle base (bouton Déployer).' },
  rd_flyingsquirrel:{ fac: 'rd', kind: 'air', name: 'Écureuil volant', hp: 240, armor: 'light', speed: 4, cost: 700, time: 10, from: 'air',
                   range: 3.5, dmg: 12, rof: .45, wc: 'small', sight: 8, voice: 'squirrel', snd: 'acorns', desc: 'Volant rapide de harcèlement. Fort contre l\'infanterie et les récolteurs.' },
  rd_squadron:   { fac: 'rd', kind: 'air', name: 'Escadrille de polatouches', hp: 420, armor: 'light', speed: 3, cost: 1300, time: 16, from: 'air', req: 'tech',
                   range: 1.6, dmg: 130, rof: 3, wc: 'bomb', splash: 1.2, arc: true, sight: 7, voice: 'squirrel', snd: 'nutspit', hit: 'coconut', proj: 'rd_hazelnut', projScale: 2.2, desc: 'Largue de lourdes noix sur les bâtiments.' },
  rd_harv:       { fac: 'rd', kind: 'veh', name: 'Chariot à glands', hp: 650, armor: 'heavy', speed: 1.2, cost: 900, time: 12, from: 'weap', harv: true,
                   sight: 4, voice: 'rdveh', desc: 'Ramasse les glands et les rapporte à la réserve.' },
  // ---- buildings (w×h cells); role: fact/powr/proc/barr/weap/tower/radar
  dt_fact:  { fac: 'dt', b: 'fact', name: 'Cour de ferme', hp: 1600, w: 3, h: 3, sight: 6, power: 20 },
  dt_powr:  { fac: 'dt', b: 'powr', name: 'Moulin à eau', hp: 450, w: 2, h: 2, cost: 300, time: 7, sight: 4, power: 100, desc: 'Donne de l\'énergie à la base.' },
  dt_proc:  { fac: 'dt', b: 'proc', name: 'Grenier à riz', hp: 1000, w: 3, h: 3, cost: 1400, time: 14, sight: 5, power: -30, req: 'powr', desc: 'Stocke le riz. Livré avec une charrette.' },
  dt_barr:  { fac: 'dt', b: 'barr', name: 'Poulailler', hp: 600, w: 2, h: 2, cost: 400, time: 8, sight: 5, power: -20, req: 'powr', desc: 'Forme l\'infanterie.' },
  dt_weap:  { fac: 'dt', b: 'weap', name: 'Atelier de bambou', hp: 1100, w: 3, h: 3, cost: 1500, time: 16, sight: 5, power: -30, req: 'proc', desc: 'Fabrique les véhicules.' },
  dt_radar: { fac: 'dt', b: 'radar', name: 'Pagode de guet', hp: 700, w: 2, h: 2, cost: 900, time: 11, sight: 9, power: -40, req: 'weap', detect: 10, power2: 'Chant de l\'aube', charge: 120, desc: 'Niveau 2. Repère les unités cachées. Chant de l\'aube : tes unités dans la zone vont 25 % plus vite pendant 20 s.' },
  dt_nest:  { fac: 'dt', b: 'tower', name: 'Nid de garde', hp: 700, w: 1, h: 1, cost: 600, time: 9, sight: 7, power: -25, req: 'barr',
              range: 6, dmg: 18, rof: .55, wc: 'small', snd: 'scootmg', desc: 'Tour de défense.' },
  dt_wall:  { fac: 'dt', b: 'wall', name: 'Haie de bambou', hp: 500, w: 1, h: 1, cost: 40, time: 0, sight: 1, power: 0, wall: true, desc: 'Mur pas cher. Pose-en autant que tu veux, puis « Annuler ».' },
  dt_firecracker: { fac: 'dt', b: 'tower', name: 'Tour à pétards', hp: 600, w: 1, h: 1, cost: 700, time: 10, sight: 9, power: -30, req: 'radar',
              range: 9, dmg: 45, rof: 1, wc: 'aa', airOnly: true, snd: 'crackers', desc: 'Défense antiaérienne à longue portée. Ne tire pas au sol.' },
  dt_mortar: { fac: 'dt', b: 'tower', name: 'Mortier à noix de coco', hp: 800, w: 1, h: 1, cost: 700, time: 10, sight: 6, power: -30, req: 'weap',
              range: 5, dmg: 75, rof: 2.2, wc: 'cannon', snd: 'coconut', desc: 'Défense antichar à courte portée.' },
  dt_bigpowr: { fac: 'dt', b: 'powr', name: 'Grand moulin à eau', hp: 900, w: 3, h: 3, cost: 700, time: 12, sight: 4, power: 200, req: 'radar', desc: 'Deux fois plus d\'énergie qu\'un moulin.' },
  dt_goldmine: { fac: 'dt', b: 'eco', name: 'Mine d\'or', hp: 700, w: 2, h: 2, cost: 1200, time: 14, sight: 4, power: -20, req: 'proc', income: 4, max: 3, desc: 'Des poulets y creusent de l\'or : rapporte de l\'argent en continu. 3 au maximum.' },
  dt_hatch: { fac: 'dt', b: 'eco', name: 'Couvoir impérial', hp: 500, w: 1, h: 1, cost: 1500, time: 14, sight: 3, power: -10, req: 'radar', income: 1.5, max: 2, desc: 'Les précieux œufs rapportent de l\'argent. 2 au maximum.' },
  dt_afld:  { fac: 'dt', b: 'air', name: 'Aéroport de la jungle', hp: 1000, w: 3, h: 2, cost: 600, time: 10, sight: 5, power: -20, req: 'weap', desc: 'Produit le cerf-volant, le Poulicoptère et le Canon à poulets.' },
  dt_temple: { fac: 'dt', b: 'tech', name: 'Temple du Coq d\'Or', hp: 1200, w: 2, h: 2, cost: 1500, time: 18, sight: 5, power: -100, req: 'radar', desc: 'Débloque le niveau 3 : Coq dragon, Catapulte, Criminal Dong Tao et le héros Dong TaoRhlélas.' },
  dt_altar: { fac: 'dt', b: 'super', name: 'Autel de l\'Aube', hp: 1200, w: 2, h: 2, cost: 2500, time: 25, sight: 4, power: -100, req: 'tech', max: 1, charge: 300,
              power2: 'Pluie d\'œufs', desc: 'Déclenche la Pluie d\'œufs toutes les 5 minutes : gros dégâts sur la zone visée. 1 au maximum.' },
  rd_fact:  { fac: 'rd', b: 'fact', name: 'Grand Sapin', hp: 1600, w: 3, h: 3, sight: 6, power: 20 },
  rd_powr:  { fac: 'rd', b: 'powr', name: 'Roue à écureuil', hp: 450, w: 2, h: 2, cost: 300, time: 7, sight: 4, power: 100, desc: 'Donne de l\'énergie à la base.' },
  rd_proc:  { fac: 'rd', b: 'proc', name: 'Réserve de noisettes', hp: 1000, w: 3, h: 3, cost: 1400, time: 14, sight: 5, power: -30, req: 'powr', income: 1, desc: 'Stocke les glands et rapporte un peu chaque seconde (réserve d\'hiver). Livrée avec un chariot.' },
  rd_barr:  { fac: 'rd', b: 'barr', name: 'Terrier de garde', hp: 600, w: 2, h: 2, cost: 400, time: 8, sight: 5, power: -20, req: 'powr', desc: 'Forme l\'infanterie.' },
  rd_weap:  { fac: 'rd', b: 'weap', name: 'Scierie', hp: 1100, w: 3, h: 3, cost: 1500, time: 16, sight: 5, power: -30, req: 'proc', desc: 'Fabrique les véhicules.' },
  rd_radar: { fac: 'rd', b: 'radar', name: 'Rocher du guetteur', hp: 700, w: 2, h: 2, cost: 900, time: 11, sight: 9, power: -40, req: 'weap', power2: 'Sifflement d\'alerte', charge: 90, desc: 'Niveau 2. Sifflement d\'alerte : dévoile une zone et les unités cachées pendant 20 s.' },
  rd_perch: { fac: 'rd', b: 'tower', name: 'Nid perché', hp: 700, w: 1, h: 1, cost: 600, time: 9, sight: 7, power: -25, req: 'barr',
              range: 6, dmg: 18, rof: .55, wc: 'small', aa: true, stealth: true, snd: 'acorns', proj: 'rd_hazelnut', desc: 'Nid anti-infanterie camouflé : invisible tant qu\'il ne tire pas. Tire aussi sur les avions.' },
  rd_palisade: { fac: 'rd', b: 'wall', name: 'Palissade de rondins', hp: 500, w: 1, h: 1, cost: 40, time: 0, sight: 1, power: 0, wall: true, desc: 'Mur pas cher. Pose-en autant que tu veux, puis « Annuler ».' },
  rd_conelauncher: { fac: 'rd', b: 'tower', name: 'Lance-pignes', hp: 800, w: 1, h: 1, cost: 700, time: 10, sight: 6, power: -30, req: 'weap',
              range: 5.5, dmg: 70, rof: 2.1, wc: 'cannon', snd: 'catapult', proj: 'rd_hazelnut', desc: 'Défense antichar.' },
  rd_bigpowr: { fac: 'rd', b: 'powr', name: 'Grande roue à écureuils', hp: 900, w: 3, h: 3, cost: 700, time: 12, sight: 4, power: 200, req: 'radar', desc: 'Deux fois plus d\'énergie que la petite roue.' },
  rd_oak:   { fac: 'rd', b: 'air', name: 'Grand Chêne', hp: 1000, w: 2, h: 2, cost: 600, time: 10, sight: 6, power: -20, req: 'weap', desc: 'Nid des écureuils volants et des escadrilles.' },
  rd_cave:  { fac: 'rd', b: 'tech', name: 'Grotte d\'hibernation', hp: 1200, w: 3, h: 3, cost: 1500, time: 18, sight: 5, power: -100, req: 'radar', desc: 'Débloque le niveau 3 : Marmotte foreuse, Catapulte, Escadrille et le Grand Siffleur.' },
  rd_summit: { fac: 'rd', b: 'super', name: 'Sommet enneigé', hp: 1200, w: 2, h: 2, cost: 2500, time: 25, sight: 4, power: -100, req: 'tech', max: 1, charge: 300,
              power2: 'Avalanche', desc: 'Déclenche une Avalanche toutes les 5 minutes : un mur de neige écrase la zone visée. 1 au maximum.' },
};
const ORDER = {
  dt: { base: ['dt_powr', 'dt_proc', 'dt_barr', 'dt_weap', 'dt_radar', 'dt_bigpowr', 'dt_afld', 'dt_goldmine', 'dt_hatch', 'dt_temple', 'dt_altar'],
        def: ['dt_wall', 'dt_nest', 'dt_mortar', 'dt_firecracker'],
        inf: ['dt_chick', 'dt_chicken', 'dt_grenadier', 'dt_motherhen', 'dt_farmer', 'dt_dragonrooster', 'dt_schweppes', 'dt_dongtaorhlelas'],
        veh: ['dt_harv', 'dt_scooter', 'dt_tractor', 'dt_ricetruck', 'dt_firecrackerlauncher', 'dt_eggcatapult', 'dt_criminal', 'dt_mcv'],
        air: ['dt_kite', 'dt_chickcopter', 'dt_chickcannon'] },
  rd: { base: ['rd_powr', 'rd_proc', 'rd_barr', 'rd_weap', 'rd_radar', 'rd_bigpowr', 'rd_oak', 'rd_cave', 'rd_summit'],
        def: ['rd_palisade', 'rd_perch', 'rd_conelauncher'],
        inf: ['rd_scout', 'rd_guard', 'rd_acorn', 'rd_herbalist', 'rd_sapper', 'rd_driller', 'rd_greatwhistler'],
        veh: ['rd_harv', 'rd_ram', 'rd_stump', 'rd_woodtank', 'rd_conecatapult', 'rd_mcv'],
        air: ['rd_flyingsquirrel', 'rd_squadron'] },
};
// ---- the real Cameo numbers (assets/stats.js, generated from the PC rules) replace the defaults above
(function applyCameo() {
  const C = window.CAMEO;
  if (!C) return;
  const dps = (w) => w.dmg * w.burst / Math.max(w.rof, .04);
  for (const [t, d] of Object.entries(DEFS)) {
    const c = C[t];
    if (!c) continue;
    d.hp = c.hp;
    if (c.cost) d.cost = c.cost;
    d.armorC = c.armor;
    if (c.sight) d.sight = Math.max(c.sight, d.kind === 'air' ? 6 : 3);
    if (c.speed) d.speed = c.speed;
    if (c.time) d.time = c.time;
    if (d.b) { d.power = c.power; if (c.income) d.income = c.income; }
    if (c.cargo) d.cargo = c.cargo;
    if (d.heal) d.heal = c.hp * .06;
    if (d.regen) d.regen = c.hp * .008;
    const ws = (c.weapons || []).filter((w) => d.b || !/Nest|Garrison|Rooftop|Bunker/i.test(w.name));
    const ground = ws.filter((w) => w.ground).sort((a, b) => dps(b) - dps(a))[0];
    const air = ws.filter((w) => w.aa).sort((a, b) => dps(b) - dps(a))[0];
    const prim = ground || air;
    if (!prim || !d.dmg) continue;
    Object.assign(d, { dmg: prim.dmg, rof: prim.rof, burst: prim.burst, range: Math.min(prim.range, 40), vs: prim.vs, pspeed: prim.pspeed });
    if (prim.minRange) d.minRange = prim.minRange;
    if (prim.spread >= .4) d.splash = prim.spread; else if (!d.arc) delete d.splash;
    d.aa = !!(prim.aa || air);
    d.airOnly = !ground;
    if (air && air !== prim) d.aaW = { dmg: air.dmg, rof: air.rof, burst: air.burst, range: air.range, vs: air.vs };
  }
})();
// which building plays each role, for the "you need X first" messages
const ROLE_TYPE = {
  dt: { fact: 'dt_fact', powr: 'dt_powr', proc: 'dt_proc', barr: 'dt_barr', weap: 'dt_weap', radar: 'dt_radar', tower: 'dt_nest', air: 'dt_afld', tech: 'dt_temple', super: 'dt_altar' },
  rd: { fact: 'rd_fact', powr: 'rd_powr', proc: 'rd_proc', barr: 'rd_barr', weap: 'rd_weap', radar: 'rd_radar', tower: 'rd_perch', air: 'rd_oak', tech: 'rd_cave', super: 'rd_summit' },
};
const VOICES = {
  chick: { sel: ['chksel1', 'chksel2'], ack: ['chkack1'], die: ['chkdie1'] },
  chicken: { sel: ['dtsel1', 'dtsel2', 'dtsel3'], ack: ['dtack1', 'dtack2', 'dtack3'], die: ['dtdie1', 'dtdie2'] },
  dtveh: { sel: ['dtvsel1', 'dtvsel2'], ack: ['dtvack1'] },
  squirrel: { sel: ['sqsel1', 'sqsel2'], ack: ['sqack1'], die: ['sqdie1'] },
  marmot: { sel: ['mrsel1', 'mrsel2', 'mrsel3'], ack: ['mrack1', 'mrack2'], die: ['mrdie1'] },
  rdveh: { sel: ['rdvsel1'], ack: ['rdvack1'] },
};
const FAC_NAME = { dt: 'Đông Tảo', rd: 'Ligue des Rongeurs' };
const RES_NAME = { dt: 'riz', rd: 'glands' };

// ---------------------------------------------------------------- small helpers
const $ = (s) => document.querySelector(s);
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
const dist = (ax, ay, bx, by) => Math.hypot(ax - bx, ay - by);
const pick = (a) => a[(Math.random() * a.length) | 0];
function rng(seed) { let s = seed >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

// ---------------------------------------------------------------- assets
const IMG = {}, TINTED = {}, SND = {};
let soundOn = true;
function loadAssets(done) {
  const names = Object.keys(META);
  let left = names.length;
  for (const n of names) {
    const im = new Image();
    im.onload = im.onerror = () => { if (--left === 0) done(); };
    im.src = 'assets/img/' + n + '.png';
    IMG[n] = im;
  }
}
// Team colour: the original sprites paint the team parts bright green; repaint them per player.
function tinted(name, team) {
  const key = name + team;
  if (TINTED[key]) return TINTED[key];
  const im = IMG[name], c = document.createElement('canvas');
  c.width = im.width; c.height = im.height;
  const g = c.getContext('2d');
  g.drawImage(im, 0, 0);
  try {
    const d = g.getImageData(0, 0, c.width, c.height), p = d.data, [tr, tg, tb] = TEAM_RGB[team];
    for (let i = 0; i < p.length; i += 4) {
      const r = p[i], gg = p[i + 1], b = p[i + 2];
      if (p[i + 3] && gg > r + 40 && gg > b + 40) {
        const v = gg / 255;
        p[i] = tr * v; p[i + 1] = tg * v; p[i + 2] = tb * v;
      }
    }
    g.putImageData(d, 0, 0);
  } catch (e) { /* canvas tainted (opened as a local file): keep original colours */ }
  return (TINTED[key] = c);
}
let audioCtx = null;
const lastPlay = {};
function snd(name, vol = 1, x, y) {
  if (G && G.demo) return;
  if (x !== undefined && NET && NET.role === 'host' && G) G.ev.push(['s', name, vol, x | 0, y | 0]);
  if (x !== undefined && G && G.vis && G.vis[idx(cellOf(x), cellOf(y))] !== 2 && G.vis[idx(cellOf(x), cellOf(y))] !== undefined) vol *= .3;
  if (!soundOn || !name) return;
  const now = performance.now();
  if (lastPlay[name] && now - lastPlay[name] < 90) return;
  if (x !== undefined && G && !onScreen(x, y, 60)) vol *= .25;
  lastPlay[name] = now;
  let a = SND[name];
  if (!a) { a = SND[name] = []; }
  let el = a.find((e) => e.paused || e.ended);
  if (!el) { if (a.length >= 4) return; el = new Audio('assets/snd/' + name + '.wav'); a.push(el); }
  el.volume = clamp(vol, 0, 1);
  el.currentTime = 0;
  el.play().catch(() => {});
}
function voice(e, kind, world) {
  const v = VOICES[e.def.voice];
  if (v && v[kind]) world ? snd(pick(v[kind]), .9, e.x, e.y) : snd(pick(v[kind]), .9);
}
function addFx(f) {
  G.fx.push(f);
  if (NET && NET.role === 'host') G.ev.push(['f', f]);
}
// message for one player: shown here if it is the local player, sent over the network otherwise
function notify(owner, text, sound) {
  if (G && G.demo) return;
  if (owner === ME) { toast(text, sound === 'alarm'); if (sound) snd(sound, .7); if (sound === 'alarm') buzz(60); }
  else if (NET && NET.role === 'host') G.ev.push(['n', owner, text, sound || '']);
}

// ---------------------------------------------------------------- game state
let G = null;
let ME = 0;      // index of the local player
let NET = null;  // multiplayer link: { role: 'host' | 'guest', conn }
const canvas = $('#world'), ctx = canvas.getContext('2d');
const mini = $('#mini'), mctx = mini.getContext('2d');
let DPR = 1, VW = 0, VH = 0;

function newGame(fac, diff, guestFac) {
  const R = rng((Math.random() * 1e9) | 0);
  G = {
    t: 0, diff, ents: [], byId: new Map(), nextId: 1, proj: [], fx: [], over: false,
    terrain: new Uint8Array(MW * MH),  // 0 grass, 1 water, 2 tree, 3 rock
    res: new Uint16Array(MW * MH),     // resource amount per cell
    occ: new Int32Array(MW * MH),      // building id occupying the cell
    vis: new Uint8Array(MW * MH),      // player 0: 0 unexplored, 1 explored, 2 visible
    cam: { x: 0, y: 0, z: 1.6 },
    sel: [], amove: false, place: null, tab: 'base',
    players: [], R, ev: [], resDirty: new Set(), parts: [], decals: [],
  };
  const efac = guestFac || (fac === 'dt' ? 'rd' : 'dt');
  G.players = [
    mkPlayer(0, fac, false),
    mkPlayer(1, efac, !guestFac),
  ];
  genMap(R);
  const bases = [[7, 54], [54, 7]];
  if (R() < .5) bases.reverse();
  G.players.forEach((p, i) => {
    const [bx, by] = bases[i];
    p.home = [bx, by];
    const f = spawnBuilding(p.fac + '_fact', i, bx - 1, by - 1);
    f.built = 1;
    const ux = (bx + (bx < 32 ? 3 : -3)) * CELL, uy = (by + (by > 32 ? -3 : 3)) * CELL;
    const starters = p.fac === 'dt' ? ['dt_chicken', 'dt_chicken', 'dt_chicken', 'dt_chick', 'dt_chick'] : ['rd_guard', 'rd_guard', 'rd_guard', 'rd_scout', 'rd_scout'];
    starters.forEach((u, k) => spawnUnit(u, i, ux + (k % 3) * 14, uy + ((k / 3) | 0) * 14));
  });
  const h = G.players[ME].home;
  G.cam.z = baseZoom();
  centerOn(h[0] * CELL, h[1] * CELL);
  renderTerrain();
  updateVision();
  buildSidebar();
}
function mkPlayer(id, fac, ai) {
  return { id, fac, ai, money: 5000, power: 0, powerUse: 0, q: { bldg: null, bwait: [], barr: [], weap: [], air: [] }, superT: 0, radarT: 0, aiState: { wave: 0, next: 30, buildIdx: 0, tick: 0 }, alive: true, home: [0, 0], lost: 0, killed: 0 };
}
function baseZoom() { return clamp(Math.min(VW, VH) / (13 * CELL), 1.2, 3); }

// ---------------------------------------------------------------- map generation
const idx = (x, y) => y * MW + x;
const inMap = (x, y) => x >= 0 && y >= 0 && x < MW && y < MH;
function genMap(R) {
  const T = G.terrain;
  // ponds and woods, kept away from the two base corners
  const farFromBases = (x, y) => dist(x, y, 7, 54) > 12 && dist(x, y, 54, 7) > 12;
  for (let k = 0; k < 4; k++) {
    const cx = 10 + R() * 44, cy = 10 + R() * 44, r = 2 + R() * 2.5;
    if (!farFromBases(cx, cy)) continue;
    for (let y = -4; y <= 4; y++) for (let x = -4; x <= 4; x++) {
      const X = Math.round(cx + x), Y = Math.round(cy + y);
      if (inMap(X, Y) && Math.hypot(x, y * 1.2) < r + R() * .8) T[idx(X, Y)] = 1;
    }
  }
  for (let k = 0; k < 26; k++) {
    const cx = R() * MW, cy = R() * MH;
    if (!farFromBases(cx, cy)) continue;
    const n = 4 + R() * 10;
    for (let j = 0; j < n; j++) {
      const X = Math.round(cx + (R() - .5) * 6), Y = Math.round(cy + (R() - .5) * 6);
      if (inMap(X, Y) && T[idx(X, Y)] === 0) T[idx(X, Y)] = R() < .85 ? 2 : 3;
    }
  }
  // map edges: a few trees for looks
  for (let i = 0; i < MW; i++) for (const [x, y] of [[i, 0], [0, i], [i, MH - 1], [MW - 1, i]]) if (R() < .5) T[idx(x, y)] = 2;
  // resource fields: one near each base, a richer pair in the middle
  const fields = [[15, 47, 3.2], [48, 16, 3.2], [8, 40, 2.6], [55, 23, 2.6], [32, 32, 4], [24, 24, 2.5], [40, 40, 2.5]];
  for (const [fx, fy, r] of fields) {
    for (let y = -6; y <= 6; y++) for (let x = -6; x <= 6; x++) {
      const X = fx + x, Y = fy + y;
      if (!inMap(X, Y)) continue;
      const d = Math.hypot(x, y);
      if (d < r + R() * 1.2) { T[idx(X, Y)] = 0; G.res[idx(X, Y)] = Math.round(300 + R() * 300 + (r - d) * 60); }
    }
  }
  // keep base areas clean
  for (const [bx, by] of [[7, 54], [54, 7]]) for (let y = -6; y <= 6; y++) for (let x = -6; x <= 6; x++) if (inMap(bx + x, by + y)) { T[idx(bx + x, by + y)] = 0; G.res[idx(bx + x, by + y)] = 0; }
}
let terrainCanvas = null, shore = [];
// smooth value noise for natural colour variation
function noise2(seed) {
  const R = rng(seed), N = 32, g = new Float32Array(N * N);
  for (let i = 0; i < N * N; i++) g[i] = R();
  const at = (x, y) => g[((y % N + N) % N) * N + ((x % N + N) % N)];
  const sm = (t) => t * t * (3 - 2 * t);
  return (x, y) => { const xi = Math.floor(x), yi = Math.floor(y), xf = sm(x - xi), yf = sm(y - yi);
    const a = at(xi, yi), b = at(xi + 1, yi), c = at(xi, yi + 1), d = at(xi + 1, yi + 1);
    return a + (b - a) * xf + (c - a) * yf + (a - b - c + d) * xf * yf; };
}
function renderTerrain() {
  const c = terrainCanvas || (terrainCanvas = document.createElement('canvas'));
  const W = MW * CELL, H = MH * CELL;
  c.width = W; c.height = H;
  const g = c.getContext('2d'), R = rng(77), n1 = noise2(11), n2 = noise2(29), n3 = noise2(53);
  // grass: two octaves of noise, drawn at 4 px for speed
  const img = g.createImageData(W, H), px = img.data;
  const isWater = (cx, cy) => inMap(cx, cy) && G.terrain[idx(cx, cy)] === 1;
  // distance to water, in pixels, for shore sand and water depth
  const wdist = new Float32Array(MW * MH).fill(99);
  for (let y = 0; y < MH; y++) for (let x = 0; x < MW; x++) {
    let best = 99;
    for (let dy = -3; dy <= 3; dy++) for (let dx = -3; dx <= 3; dx++) if (isWater(x + dx, y + dy) !== isWater(x, y)) best = Math.min(best, Math.hypot(dx, dy));
    wdist[idx(x, y)] = best;
  }
  // blurred water mask, sampled smoothly so coasts are round instead of square
  const wm = new Float32Array(MW * MH);
  for (let y = 0; y < MH; y++) for (let x = 0; x < MW; x++) { let s2 = 0, n = 0; for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) { const X = clamp(x + dx, 0, MW - 1), Y = clamp(y + dy, 0, MH - 1); s2 += G.terrain[idx(X, Y)] === 1 ? 1 : 0; n++; } wm[idx(x, y)] = s2 / n; }
  const wAt = (fx, fy) => { fx = clamp(fx - .5, 0, MW - 1.001); fy = clamp(fy - .5, 0, MH - 1.001); const xi = fx | 0, yi = fy | 0, xf = fx - xi, yf = fy - yi, X1 = Math.min(MW - 1, xi + 1), Y1 = Math.min(MH - 1, yi + 1);
    return wm[idx(xi, yi)] * (1 - xf) * (1 - yf) + wm[idx(X1, yi)] * xf * (1 - yf) + wm[idx(xi, Y1)] * (1 - xf) * yf + wm[idx(X1, Y1)] * xf * yf; };
  for (let y = 0; y < H; y += 2) for (let x = 0; x < W; x += 2) {
    const cx = (x / CELL) | 0, cy = (y / CELL) | 0, wv = wAt(x / CELL, y / CELL) + (n3(x / 9, y / 9) - .5) * .12;
    const t = wv > .5 ? 1 : G.terrain[idx(cx, cy)] === 1 ? 0 : G.terrain[idx(cx, cy)];
    const a = n1(x / 160, y / 160), b = n2(x / 48, y / 48), d = n3(x / 14, y / 14);
    let r, gg, bb;
    if (t === 1) {
      const depth = clamp((wv - .5) * 2.4, 0, 1);
      r = 70 - depth * 40 + b * 8; gg = 140 - depth * 55 + b * 10; bb = 165 - depth * 20 + a * 12;
      if (wv < .56) { r += 60; gg += 50; bb += 40; }  // foam line
    } else {
      // greens with drier patches, sand near water
      const dry = Math.max(0, a - .55) * 2.2;
      r = 78 + b * 22 + dry * 60 + d * 8; gg = 118 + b * 26 + dry * 25 + d * 10; bb = 50 + b * 10 + dry * 15;
      if (wv > .28) { const k = clamp((wv - .28) / .14, 0, 1); r = r * (1 - k) + (205 + d * 20) * k; gg = gg * (1 - k) + (185 + d * 16) * k; bb = bb * (1 - k) + (130 + d * 10) * k; }
    }
    for (let k = 0; k < 4; k++) { const o = ((y + (k >> 1)) * W + x + (k & 1)) * 4; px[o] = r; px[o + 1] = gg; px[o + 2] = bb; px[o + 3] = 255; }
  }
  g.putImageData(img, 0, 0);
  // grass tufts and little flowers
  for (let k = 0; k < MW * MH * 1.6; k++) {
    const x = R() * W, y = R() * H, t = G.terrain[idx((x / CELL) | 0, (y / CELL) | 0)];
    if (t === 1) continue;
    if (R() < .9) { g.strokeStyle = R() < .5 ? 'rgba(40,80,25,.45)' : 'rgba(150,190,90,.4)'; g.lineWidth = 1; g.beginPath(); g.moveTo(x, y); g.lineTo(x - 1.5, y - 3); g.moveTo(x, y); g.lineTo(x + 1.5, y - 3.5); g.stroke(); }
    else { g.fillStyle = ['#f4e9a8', '#f7f7f0', '#e8a3c7', '#bfd7ff'][(R() * 4) | 0]; g.fillRect(x, y, 1.5, 1.5); }
  }
  // soft shadows and tree crowns, rocks
  shore = [];
  for (let y = 0; y < MH; y++) for (let x = 0; x < MW; x++) {
    const t = G.terrain[idx(x, y)], cx = x * CELL + 12, cy = y * CELL + 12;
    if (t === 1 && wdist[idx(x, y)] <= 1.5) shore.push([x, y]);
    if (t === 2) {
      g.fillStyle = 'rgba(0,0,0,.22)'; g.beginPath(); g.ellipse(cx + 5, cy + 8, 12, 6, 0, 0, 7); g.fill();
      g.fillStyle = '#4b2f17'; g.fillRect(cx - 1.5, cy + 1, 3, 9);
      const hue = R();
      for (const [ox, oy, rr, l] of [[0, -2, 10, 0], [-4, -6, 6, 1], [4, -5, 6, 1], [0, -9, 5, 2]]) {
        g.fillStyle = l === 0 ? `rgb(${32 + hue * 12},${78 + hue * 20},${34})` : l === 1 ? `rgb(${44 + hue * 14},${98 + hue * 20},${40})` : `rgb(${86 + hue * 20},${140 + hue * 20},${58})`;
        g.beginPath(); g.arc(cx + ox, cy + oy, rr, 0, 7); g.fill();
      }
    } else if (t === 3) {
      g.fillStyle = 'rgba(0,0,0,.25)'; g.beginPath(); g.ellipse(cx + 3, cy + 6, 10, 5, 0, 0, 7); g.fill();
      g.fillStyle = '#7a7268'; g.beginPath(); g.ellipse(cx, cy + 2, 9, 7, 0, 0, 7); g.fill();
      g.fillStyle = '#a29a8c'; g.beginPath(); g.ellipse(cx - 2, cy - 1, 6, 4, -.3, 0, 7); g.fill();
      g.fillStyle = '#c4bcae'; g.beginPath(); g.ellipse(cx - 3, cy - 2, 2.5, 1.5, -.3, 0, 7); g.fill();
    }
  }
  // gentle vignette on the map border
  const vg = g.createRadialGradient(W / 2, H / 2, W * .35, W / 2, H / 2, W * .75);
  vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,.25)');
  g.fillStyle = vg; g.fillRect(0, 0, W, H);
}
// moving glints on water and foam along the shore
function drawWater(x0, y0, x1, y1) {
  const t = performance.now() / 1000;
  ctx.save();
  for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
    if (G.terrain[idx(x, y)] !== 1 || G.vis[idx(x, y)] === 0) continue;
    const ph = Math.sin(t * 1.3 + x * 1.7 + y * 2.3);
    if (ph > .55) { ctx.fillStyle = `rgba(210,235,255,${(ph - .55) * .7})`; ctx.fillRect(x * CELL + 5 + Math.sin(t + y) * 4, y * CELL + 9 + ((x * 7) % 9), 8, 1); }
  }
  ctx.restore();
}

// ---------------------------------------------------------------- entities
function addEnt(e) { e.id = G.nextId++; G.ents.push(e); G.byId.set(e.id, e); return e; }
function spawnUnit(type, owner, x, y) {
  const def = DEFS[type];
  const e = addEnt({ type, def, owner, unit: true, x, y, hp: def.hp, face: 0, tface: 0, path: null, order: { t: 'idle' }, cd: 0, anim: 0, carry: 0, hstate: null, stuck: 0, scan: Math.random() * .5 });
  if (def.harv) { e.order = { t: 'harvest' }; e.hstate = 'seek'; }
  return e;
}
function spawnBuilding(type, owner, cx, cy) {
  const def = DEFS[type];
  const e = addEnt({ type, def, owner, bldg: true, cx, cy, w: def.w, h: def.h, x: (cx + def.w / 2) * CELL, y: (cy + def.h / 2) * CELL, hp: def.hp, built: 0, cd: 0, scan: 0 });
  for (let y = 0; y < def.h; y++) for (let x = 0; x < def.w; x++) { G.occ[idx(cx + x, cy + y)] = e.id; if (G.res[idx(cx + x, cy + y)]) { G.res[idx(cx + x, cy + y)] = 0; G.resDirty && G.resDirty.add(idx(cx + x, cy + y)); } }
  recalcPower(owner);
  return e;
}
function recalcPower(owner) {
  const p = G.players[owner];
  p.power = 0; p.powerUse = 0;
  for (const e of G.ents) if (e.bldg && e.owner === owner && e.hp > 0) { const v = e.def.power || 0; if (v > 0) p.power += v; else p.powerUse -= v; }
}
const lowPower = (p) => p.powerUse > p.power;
const has = (owner, role) => G.ents.some((e) => e.bldg && e.owner === owner && e.hp > 0 && e.def.b === role);
function reqMet(owner, type) {
  const r = DEFS[type].req;
  if (!r) return true;
  return has(owner, r);
}
function producerFor(owner, type) {
  const role = DEFS[type].from;
  return G.ents.find((e) => e.bldg && e.owner === owner && e.hp > 0 && e.def.b === role);
}
const isEnemy = (a, b) => a.owner !== b.owner;
function radiusOf(e) { return e.bldg ? Math.max(e.w, e.h) * CELL / 2 : e.def.kind === 'inf' ? 5 : 10; }
// distance from a point to an entity's edge
function edgeDist(x, y, e) {
  if (!e.bldg) return Math.max(0, dist(x, y, e.x, e.y) - radiusOf(e) * .6);
  const x0 = e.cx * CELL, y0 = e.cy * CELL, x1 = x0 + e.w * CELL, y1 = y0 + e.h * CELL;
  const dx = Math.max(x0 - x, 0, x - x1), dy = Math.max(y0 - y, 0, y - y1);
  return Math.hypot(dx, dy);
}

// ---------------------------------------------------------------- pathfinding (A*, 8 directions)
const passable = (x, y) => inMap(x, y) && G.terrain[idx(x, y)] === 0 && G.occ[idx(x, y)] === 0;
function findPath(sx, sy, tx, ty, maxNodes = 6000) {
  sx = clamp(sx, 0, MW - 1); sy = clamp(sy, 0, MH - 1);
  tx = clamp(tx, 0, MW - 1); ty = clamp(ty, 0, MH - 1);
  if (!passable(tx, ty)) { const n = nearestFree(tx, ty, 6); if (!n) return null; [tx, ty] = n; }
  const N = MW * MH, g = new Float32Array(N).fill(1e9), from = new Int32Array(N).fill(-1), closed = new Uint8Array(N);
  const heap = [];
  const push = (i, f) => { heap.push([f, i]); let k = heap.length - 1; while (k > 0) { const p = (k - 1) >> 1; if (heap[p][0] <= heap[k][0]) break; [heap[p], heap[k]] = [heap[k], heap[p]]; k = p; } };
  const pop = () => { const top = heap[0], last = heap.pop(); if (heap.length) { heap[0] = last; let k = 0; for (;;) { const l = 2 * k + 1, r = l + 1; let m = k; if (l < heap.length && heap[l][0] < heap[m][0]) m = l; if (r < heap.length && heap[r][0] < heap[m][0]) m = r; if (m === k) break; [heap[m], heap[k]] = [heap[k], heap[m]]; k = m; } } return top; };
  const h = (x, y) => { const dx = Math.abs(x - tx), dy = Math.abs(y - ty); return Math.max(dx, dy) + .414 * Math.min(dx, dy); };
  const s = idx(sx, sy), t = idx(tx, ty);
  g[s] = 0; push(s, h(sx, sy));
  let best = s, bestH = h(sx, sy), count = 0;
  while (heap.length && count++ < maxNodes) {
    const [, i] = pop();
    if (closed[i]) continue;
    closed[i] = 1;
    if (i === t) { best = t; break; }
    const x = i % MW, y = (i / MW) | 0;
    const hh = h(x, y);
    if (hh < bestH) { bestH = hh; best = i; }
    for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
      if (!dx && !dy) continue;
      const X = x + dx, Y = y + dy;
      if (!passable(X, Y) && idx(X, Y) !== s) continue;
      if (dx && dy && (!passable(x + dx, y) || !passable(x, y + dy))) continue;
      const j = idx(X, Y), ng = g[i] + (dx && dy ? 1.414 : 1);
      if (ng < g[j]) { g[j] = ng; from[j] = i; push(j, ng + h(X, Y)); }
    }
  }
  const path = [];
  for (let i = best; i !== s && i !== -1; i = from[i]) path.push([(i % MW) * CELL + 12, ((i / MW) | 0) * CELL + 12]);
  path.reverse();
  return smoothPath(path, sx, sy);
}
// drop waypoints that lie on a straight walkable line
function smoothPath(p, sx, sy) {
  if (p.length < 3) return p;
  const out = [];
  let ax = sx * CELL + 12, ay = sy * CELL + 12, k = 0;
  while (k < p.length) {
    let far = k;
    for (let j = Math.min(p.length - 1, k + 8); j > k; j--) if (lineFree(ax, ay, p[j][0], p[j][1])) { far = j; break; }
    out.push(p[far]); ax = p[far][0]; ay = p[far][1]; k = far + 1;
  }
  return out;
}
function lineFree(x0, y0, x1, y1) {
  const n = Math.ceil(dist(x0, y0, x1, y1) / 8);
  for (let i = 1; i <= n; i++) {
    const x = x0 + (x1 - x0) * i / n, y = y0 + (y1 - y0) * i / n;
    for (const [ox, oy] of [[-6, -6], [6, -6], [-6, 6], [6, 6]]) if (!passable(Math.floor((x + ox) / CELL), Math.floor((y + oy) / CELL))) return false;
  }
  return true;
}
function nearestFree(x, y, maxR) {
  for (let r = 0; r <= maxR; r++) for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) {
    if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
    if (passable(x + dx, y + dy)) return [x + dx, y + dy];
  }
  return null;
}

// ---------------------------------------------------------------- orders
function orderMove(units, wx, wy, attackMove) {
  if (!units.length) return;
  const tx = Math.floor(wx / CELL), ty = Math.floor(wy / CELL);
  // spread destination cells in a spiral so a group does not pile on one point
  const spots = [];
  for (let r = 0; spots.length < units.length && r < 8; r++) for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) {
    if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
    if (passable(tx + dx, ty + dy)) spots.push([tx + dx, ty + dy]);
  }
  units.forEach((u, i) => {
    const s = spots[i] || spots[spots.length - 1] || [tx, ty];
    // infantry share a cell three by three
    const ox = u.def.kind === 'inf' ? ((i % 3) - 1) * 6 : 0;
    u.order = { t: attackMove ? 'amove' : 'move', x: s[0] * CELL + 12 + ox, y: s[1] * CELL + 12, tx: s[0], ty: s[1] };
    u.target = null;
    u.path = u.def.kind === 'air' ? null : findPath(Math.floor(u.x / CELL), Math.floor(u.y / CELL), s[0], s[1]);
    if (u.def.harv) u.hstate = null;
  });
}
function orderAttack(units, target) {
  for (const u of units) {
    if (u.def.harv || !canTarget(u, target)) continue;
    u.order = { t: 'attack', id: target.id };
    u.target = target; u.path = null; u.repath = 0;
  }
}

// ---------------------------------------------------------------- simulation
function update(dt) {
  G.t += dt;
  G.heroes = G.ents.filter((e) => e.unit && e.hp > 0 && (e.def.aura || e.def.slow));
  G.detectors = G.ents.filter((e) => e.hp > 0 && e.def.detect);
  G.reveals = (G.reveals || []).filter((r) => r.until > G.t);
  for (const p of G.players) { updateProduction(p, dt); chargePowers(p, dt); }
  for (const st of G.strikes || []) updateStrike(st, dt);
  if (G.bursts && G.bursts.length) G.bursts = G.bursts.filter((b) => { if (G.t < b.at) return true; const s = G.byId.get(b.src), t = G.byId.get(b.tid); if (s && t && s.hp > 0 && t.hp > 0) fire(s, t, true); return false; });
  if (G.strikes) G.strikes = G.strikes.filter((st) => !st.done);
  for (const e of G.ents) {
    if (e.hp <= 0) continue;
    if (e.unit) updateUnit(e, dt); else updateBuilding(e, dt);
  }
  separate();
  for (const pr of G.proj) updateProj(pr, dt);
  G.proj = G.proj.filter((p) => !p.done);
  for (const f of G.fx) f.t += dt;
  G.fx = G.fx.filter((f) => f.t < f.life);
  // remove the dead
  let removed = false;
  for (const e of G.ents) { if (e.hp <= 0 && !e.gone) { onDeath(e); removed = true; } else if (e.boarded) removed = true; }
  if (removed) {
    for (const e of G.ents) if (e.boarded) G.byId.delete(e.id);
    G.ents = G.ents.filter((e) => !e.gone && !e.boarded);
    G.sel = G.sel.filter((e) => !e.gone && !e.boarded);
  }
  if ((G.t * 4 | 0) !== ((G.t - dt) * 4 | 0)) updateVision();
  for (const p of G.players) if (p.ai) runAI(p, dt);
  checkEnd();
}
function onDeath(e) {
  e.gone = true;
  G.byId.delete(e.id);
  if (e.vanish) {
    if (e.bldg) { for (let y = 0; y < e.h; y++) for (let x = 0; x < e.w; x++) if (G.occ[idx(e.cx + x, e.cy + y)] === e.id) G.occ[idx(e.cx + x, e.cy + y)] = 0; recalcPower(e.owner); }
    return;
  }
  if (e.load) { G.players[e.owner].lost += e.load.length; e.load = []; }
  if (e.bldg) {
    for (let y = 0; y < e.h; y++) for (let x = 0; x < e.w; x++) if (G.occ[idx(e.cx + x, e.cy + y)] === e.id) G.occ[idx(e.cx + x, e.cy + y)] = 0;
    for (let k = 0; k < e.w * e.h; k++) addFx({ k: 'boom', x: e.cx * CELL + Math.random() * e.w * CELL, y: e.cy * CELL + Math.random() * e.h * CELL, t: -Math.random() * .6, life: .7, r: 16 });
    snd('bigcannon', 1, e.x, e.y);
    recalcPower(e.owner);
    notify(e.owner, e.def.name + ' détruit !');
  } else {
    if (e.def.kind === 'inf') { addFx({ k: 'corpse', type: e.type, owner: e.owner, x: e.x, y: e.y, t: 0, life: 1.6 }); voice(e, 'die', true); }
    else { addFx({ k: 'boom', x: e.x, y: e.y, t: 0, life: .7, r: 18 }); snd('coconut', .8, e.x, e.y); }
  }
  G.players[e.owner].lost++;
}
function updateBuilding(e, dt) {
  if (e.built < 1) { e.built = Math.min(1, e.built + dt / 1.2); return; }
  if (e.def.income) G.players[e.owner].money += e.def.income * dt;
  if (e.repairing) {
    const p = G.players[e.owner], heal = Math.min(e.def.hp - e.hp, e.def.hp * .03 * dt), price = (e.def.cost || 500) * .5 * heal / e.def.hp;
    if (heal <= 0) e.repairing = false;
    else if (p.money >= price) { e.hp += heal; p.money -= price; if (Math.random() < dt * 3) addFx({ k: 'spark', x: e.x + (Math.random() - .5) * e.w * CELL, y: e.y + (Math.random() - .5) * e.h * CELL, t: 0, life: .4 }); }
  }
  if (e.def.b !== 'tower') return;
  e.cd -= dt * (lowPower(G.players[e.owner]) ? .5 : 1);
  e.scan -= dt;
  if (e.revealT > 0) e.revealT -= dt;
  if (e.target && (e.target.hp <= 0 || edgeDist(e.x, e.y, e.target) > e.def.range * CELL || hiddenFrom(e.target, e.owner))) e.target = null;
  if (!e.target && e.scan <= 0) { e.scan = .4; e.target = findEnemy(e, e.def.range); }
  if (e.target) e.tface = Math.atan2(e.target.x - e.x, e.target.y - e.y);
  if (e.target && e.cd <= 0) { fire(e, e.target); e.cd = weaponFor(e, e.target).rof; }
}
function findEnemy(e, rangeCells, preferUnits = true) {
  const R = rangeCells * CELL;
  let best = null, bd = 1e9;
  for (const o of G.ents) {
    if (o.hp <= 0 || o.owner === e.owner || !canTarget(e, o) || hiddenFrom(o, e.owner)) continue;
    const d = edgeDist(e.x, e.y, o);
    if (d > R) continue;
    const score = d + (o.bldg && preferUnits ? 200 : 0) + (o.def.harv ? 40 : 0);
    if (score < bd) { bd = score; best = o; }
  }
  return best;
}
function updateUnit(u, dt) {
  const d = u.def;
  u.cd -= dt;
  u.anim += dt;
  if (d.regen && u.hp < d.hp) u.hp = Math.min(d.hp, u.hp + d.regen * dt);
  if (u.revealT > 0) u.revealT -= dt;
  if (u.boostT > 0) u.boostT -= dt;
  if (d.burrow) u.still = u.moving || u.cd > d.rof - .3 ? 0 : (u.still || 0) + dt;
  if (d.harv) { updateHarvester(u, dt); return; }
  if (d.heal) healNearby(u, dt);
  if (u.order.t === 'eng' || u.order.t === 'enter') { updateApproach(u, dt); return; }
  if (d.kind === 'air') { updateAir(u, dt); return; }
  const o = u.order;
  // pick targets: idle units defend themselves, attack-move units engage what they meet
  u.scan -= dt;
  if (d.dmg && (o.t === 'idle' || o.t === 'amove' || o.t === 'guard') && u.scan <= 0) {
    u.scan = .5;
    const en = findEnemy(u, o.t === 'amove' ? d.sight : Math.max(d.range + 1.5, d.sight - 1));
    if (en) { u.prevOrder = o.t === 'amove' ? o : null; u.order = { t: 'attack', id: en.id, auto: true, ox: u.x, oy: u.y }; u.target = en; u.path = null; }
  }
  if (u.order.t === 'attack') {
    const t = G.byId.get(u.order.id);
    if (!t || t.hp <= 0 || !canTarget(u, t) || hiddenFrom(t, u.owner)) { resumeAfterAttack(u); return; }
    // auto-engaged idle units do not chase far from where they stood
    if (u.order.auto && !u.prevOrder && dist(u.x, u.y, u.order.ox, u.order.oy) > 8 * CELL) { u.order = { t: 'move', x: u.order.ox, y: u.order.oy }; u.path = findPath(cellOf(u.x), cellOf(u.y), cellOf(u.order.x), cellOf(u.order.y)); return; }
    const ed = edgeDist(u.x, u.y, t);
    if (ed <= d.range * CELL && !(d.minRange && ed < d.minRange * CELL)) {
      u.path = null; u.moving = false;
      const want = Math.atan2(t.x - u.x, t.y - u.y);
      if (d.turret) { u.tface = turn(u.tface ?? u.face, want, 6 * dt); if (Math.abs(angDiff(u.tface, want)) < .2 && u.cd <= 0) { fire(u, t); u.cd = weaponFor(u, t).rof; } }
      else { u.face = turn(u.face, want, (d.kind === 'inf' ? 14 : 4) * dt); if (Math.abs(angDiff(u.face, want)) < .3 && u.cd <= 0) { fire(u, t); u.cd = weaponFor(u, t).rof; u.shootT = .35; } }
      return;
    }
    // chase
    u.repath = (u.repath || 0) - dt;
    if (!u.path || !u.path.length || u.repath <= 0) {
      u.repath = 1;
      const tx = t.bldg ? clamp(cellOf(u.x), t.cx - 1, t.cx + t.w) : cellOf(t.x), ty = t.bldg ? clamp(cellOf(u.y), t.cy - 1, t.cy + t.h) : cellOf(t.y);
      u.path = findPath(cellOf(u.x), cellOf(u.y), tx, ty, 3000);
    }
    followPath(u, dt);
    return;
  }
  if (o.t === 'move' || o.t === 'amove') {
    if (!u.path || !u.path.length) {
      if (dist(u.x, u.y, o.x, o.y) > 3) { stepTo(u, o.x, o.y, dt); if (u.stuck > 1) finishMove(u); }
      else finishMove(u);
      return;
    }
    followPath(u, dt);
    if (u.stuck > 2) { u.stuck = 0; u.path = findPath(cellOf(u.x), cellOf(u.y), o.tx ?? cellOf(o.x), o.ty ?? cellOf(o.y)); if (!u.path || !u.path.length) finishMove(u); }
    return;
  }
  u.moving = false;
}
// ---- special units
function canTarget(a, t) {
  const d = a.def;
  if (!d.dmg) return false;
  if (t.def.kind === 'air') return !!d.aa;
  return !d.airOnly;
}
function speedMul(u) {
  let k = u.boostT > 0 ? 1.25 : 1;
  for (const h of G.heroes || []) {
    if (h.def.aura === 'speed' && h.owner === u.owner && h !== u && dist(h.x, h.y, u.x, u.y) < 4 * CELL) k *= 1.2;
    if (h.def.slow && h.owner !== u.owner && dist(h.x, h.y, u.x, u.y) < 3 * CELL) k *= .6;
  }
  return k;
}
function healNearby(u, dt) {
  let any = false;
  for (const o of G.ents) if (o.unit && o !== u && o.owner === u.owner && o.hp > 0 && o.hp < o.def.hp && o.def.kind === 'inf' && dist(o.x, o.y, u.x, u.y) < 2.5 * CELL) { o.hp = Math.min(o.def.hp, o.hp + u.def.heal * dt); any = true; }
  if (any) u.shootT = .2;
  // idle healers walk to the closest wounded soldier nearby
  if (u.order.t === 'idle' && (u.scan -= dt) <= 0) {
    u.scan = 1;
    let best = null, bd = u.def.sight * CELL;
    for (const o of G.ents) if (o.unit && o !== u && o.owner === u.owner && o.hp > 0 && o.hp < o.def.hp * .9 && o.def.kind === 'inf') { const dd = dist(o.x, o.y, u.x, u.y); if (dd > 2 * CELL && dd < bd) { bd = dd; best = o; } }
    if (best) orderMove([u], best.x, best.y, false);
  }
}
// engineers walking to a building, infantry walking to a transport
function updateApproach(u, dt) {
  const t = G.byId.get(u.order.id);
  if (!t || t.hp <= 0) { finishMove(u); return; }
  const near = u.order.t === 'enter' ? dist(u.x, u.y, t.x, t.y) < 18 : edgeDist(u.x, u.y, t) < 10;
  if (near) {
    if (u.order.t === 'enter') {
      t.load = t.load || [];
      if (t.load.length >= t.def.cargo || t.owner !== u.owner) { finishMove(u); return; }
      t.load.push(u); u.boarded = true; u.order = { t: 'idle' }; u.path = null;
      return;
    }
    if (t.owner !== u.owner) captureBuilding(t, u.owner);
    else { t.hp = t.def.hp; notify(u.owner, t.def.name + ' réparé'); }
    u.vanish = true; u.hp = 0;
    return;
  }
  u.repath = (u.repath || 0) - dt;
  if (!u.path || !u.path.length || u.repath <= 0) {
    u.repath = 1.2;
    const tx = t.bldg ? clamp(cellOf(u.x), t.cx - 1, t.cx + t.w) : cellOf(t.x), ty = t.bldg ? clamp(cellOf(u.y), t.cy - 1, t.cy + t.h) : cellOf(t.y);
    u.path = findPath(cellOf(u.x), cellOf(u.y), tx, ty, 3000);
  }
  followPath(u, dt);
  if (!u.path || !u.path.length) stepTo(u, t.x, t.y, dt);
}
function captureBuilding(b, owner) {
  const old = b.owner;
  b.owner = owner; b.target = null;
  recalcPower(old); recalcPower(owner);
  notify(owner, b.def.name + ' capturé !', 'crackers');
  notify(old, 'Un ennemi a capturé ton ' + b.def.name.toLowerCase() + ' !', 'alarm');
  G.players[old].lost++;
}
function unload(t) {
  if (!t.load || !t.load.length) return;
  for (const u of t.load) {
    const c = nearestFree(cellOf(t.x), cellOf(t.y) + 1, 4) || [cellOf(t.x), cellOf(t.y)];
    u.x = c[0] * CELL + 12 + (Math.random() - .5) * 8; u.y = c[1] * CELL + 12; u.boarded = false; u.order = { t: 'idle' }; u.path = null; u.hp = Math.max(1, u.hp);
    G.ents.push(u); G.byId.set(u.id, u);
  }
  t.load = [];
}
function deployMcv(u) {
  const cx = cellOf(u.x) - 1, cy = cellOf(u.y) - 1, d = DEFS[u.def.mcv];
  for (let y = 0; y < d.h; y++) for (let x = 0; x < d.w; x++) {
    const X = cx + x, Y = cy + y;
    if (!inMap(X, Y) || X < 1 || Y < 1 || X >= MW - 1 || Y >= MH - 1 || G.terrain[idx(X, Y)] !== 0 || G.occ[idx(X, Y)]) return false;
    for (const o of G.ents) if (o.unit && o !== u && o.hp > 0 && o.def.kind !== 'air' && cellOf(o.x) === X && cellOf(o.y) === Y) return false;
  }
  u.vanish = true; u.hp = 0;
  spawnBuilding(u.def.mcv, u.owner, cx, cy);
  return true;
}
// aircraft ignore the ground: they fly straight
function updateAir(u, dt) {
  const d = u.def, o = u.order;
  u.scan -= dt;
  if (d.dmg && (o.t === 'idle' || o.t === 'amove') && u.scan <= 0) {
    u.scan = .5;
    const en = findEnemy(u, d.sight);
    if (en) { u.prevOrder = o.t === 'amove' ? o : null; u.order = { t: 'attack', id: en.id, auto: true, ox: u.x, oy: u.y }; }
  }
  if (u.order.t === 'attack') {
    const t = G.byId.get(u.order.id);
    if (!t || t.hp <= 0 || !canTarget(u, t) || hiddenFrom(t, u.owner)) { resumeAfterAttack(u); return; }
    if (edgeDist(u.x, u.y, t) <= d.range * CELL) {
      const want = Math.atan2(t.x - u.x, t.y - u.y);
      u.face = turn(u.face, want, 6 * dt); u.tface = u.face;
      if (u.cd <= 0) { fire(u, t); u.cd = weaponFor(u, t).rof; }
      flyTo(u, t.x + Math.sin(G.t * 1.7 + u.id) * 14, t.y + Math.cos(G.t * 1.7 + u.id) * 14, dt, .35);
    } else flyTo(u, t.x, t.y, dt);
    return;
  }
  if (o.t === 'move' || o.t === 'amove') { if (dist(u.x, u.y, o.x, o.y) < 6) finishMove(u); else flyTo(u, o.x, o.y, dt); return; }
  u.moving = false;
}
function flyTo(u, x, y, dt, k = 1) {
  const want = Math.atan2(x - u.x, y - u.y);
  u.face = turn(u.face, want, 4 * dt); u.tface = u.face;
  const sp = u.def.speed * CELL * dt * k * speedMul(u), dd = dist(u.x, u.y, x, y), m = Math.min(1, sp / Math.max(dd, .001));
  u.x = clamp(u.x + (x - u.x) * m, 4, MW * CELL - 4); u.y = clamp(u.y + (y - u.y) * m, 4, MH * CELL - 4);
  u.moving = true;
}
// stealth: burrowed marmots, drillers and camouflaged nests are hidden from a player without a detector nearby
function hiddenFrom(e, viewer) {
  if (e.owner === viewer) return false;
  const st = e.def.stealth || (e.def.burrow && (e.still || 0) > 2);
  if (!st || e.revealT > 0) return false;
  for (const o of G.detectors || []) if (o.owner === viewer && dist(o.x, o.y, e.x, e.y) <= (o.bldg ? o.def.detect : 2.5) * CELL) return false;
  for (const r of G.reveals || []) if (r.owner === viewer && dist(r.x, r.y, e.x, e.y) < r.r) return false;
  return true;
}
function finishMove(u) { u.order = { t: 'idle' }; u.path = null; u.moving = false; u.stuck = 0; }
function resumeAfterAttack(u) {
  u.target = null;
  if (u.prevOrder) { const o = u.prevOrder; u.prevOrder = null; u.order = o; u.path = findPath(cellOf(u.x), cellOf(u.y), cellOf(o.x), cellOf(o.y)); }
  else u.order = { t: 'idle' };
}
const cellOf = (v) => clamp(Math.floor(v / CELL), 0, MW - 1);
function angDiff(a, b) { let d = b - a; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return d; }
function turn(a, b, max) { const d = angDiff(a, b); return Math.abs(d) <= max ? b : a + Math.sign(d) * max; }
function followPath(u, dt) {
  if (!u.path || !u.path.length) { u.moving = false; return; }
  const [wx, wy] = u.path[0];
  const d = dist(u.x, u.y, wx, wy);
  if (d < 4) { u.path.shift(); u.wpBest = 1e9; u.wpT = 0; return; }
  // progress watch: units pushing against each other for the same spot give up on it
  if (d < (u.wpBest ?? 1e9) - 1) { u.wpBest = d; u.wpT = 0; } else u.wpT = (u.wpT || 0) + dt;
  if (u.wpT > 1 && d < 20) { u.path.shift(); u.wpBest = 1e9; u.wpT = 0; return; }
  if (u.wpT > 2.5) { u.stuck = 3; u.wpT = 0; u.wpBest = 1e9; }
  stepTo(u, wx, wy, dt);
}
function stepTo(u, x, y, dt) {
  const want = Math.atan2(x - u.x, y - u.y);
  const veh = u.def.kind === 'veh';
  u.face = turn(u.face, want, (veh ? 5 : 16) * dt);
  if (veh && Math.abs(angDiff(u.face, want)) > .6) { u.moving = false; return; }
  const sp = u.def.speed * CELL * dt * speedMul(u);
  const ox = u.x, oy = u.y;
  const d = dist(u.x, u.y, x, y), k = Math.min(1, sp / Math.max(d, .001));
  const nx = u.x + (x - u.x) * k, ny = u.y + (y - u.y) * k;
  if (passable(cellOf(nx), cellOf(ny))) { u.x = nx; u.y = ny; }
  else if (passable(cellOf(nx), cellOf(u.y))) u.x = nx;
  else if (passable(cellOf(u.x), cellOf(ny))) u.y = ny;
  u.moving = true;
  if (!veh) u.tface = u.face;
  const moved = dist(ox, oy, u.x, u.y);
  u.stuck = moved < sp * .3 ? (u.stuck || 0) + dt : 0;
}
// light push between overlapping units
function separate() {
  const grid = new Map();
  for (const e of G.ents) if (e.unit && e.hp > 0) { const k = cellOf(e.x) + cellOf(e.y) * MW; (grid.get(k) || grid.set(k, []).get(k)).push(e); }
  for (const e of G.ents) {
    if (!e.unit || e.hp <= 0) continue;
    const cx = cellOf(e.x), cy = cellOf(e.y), re = radiusOf(e);
    for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
      const l = grid.get(cx + dx + (cy + dy) * MW);
      if (!l) continue;
      for (const o of l) {
        if (o.id <= e.id) continue;
        const d = dist(e.x, e.y, o.x, o.y), min = (re + radiusOf(o)) * .8;
        if (d >= min || d === 0 && Math.random() < .5) continue;
        const ux = d ? (e.x - o.x) / d : 1, uy = d ? (e.y - o.y) / d : 0, push = (min - d) * .25;
        const moveE = !e.moving || o.moving, moveO = !o.moving || e.moving;
        if (moveE) tryNudge(e, ux * push, uy * push);
        if (moveO) tryNudge(o, -ux * push, -uy * push);
      }
    }
  }
}
function tryNudge(e, dx, dy) { const nx = e.x + dx, ny = e.y + dy; if (passable(cellOf(nx), cellOf(ny))) { e.x = nx; e.y = ny; } }

// ---------------------------------------------------------------- combat
function weaponFor(src, t) {
  const d = src.def;
  return t && t.def.kind === 'air' && d.aaW ? Object.assign({}, d, d.aaW) : d;
}
function fire(src, t, extra) {
  const d = weaponFor(src, t);
  src.revealT = 2.5;
  if (!extra && d.burst > 1) for (let k = 1; k < d.burst; k++) (G.bursts = G.bursts || []).push({ src: src.id, tid: t.id, at: G.t + k * .14 });
  const sx = src.x, sy = src.y - (src.bldg ? 14 : 4);
  snd(d.snd, .55, src.x, src.y);
  if (d.arc || d.proj) {
    const tt = dist(sx, sy, t.x, t.y) / ((d.arc ? 5 : 11) * CELL) + .1;
    const spread = d.arc ? (Math.random() - .5) * CELL * .6 : 0;
    G.proj.push({ src: src.id, owner: src.owner, def: d, x0: sx, y0: sy, x1: t.x + spread, y1: t.y + spread * .7, tid: t.id, t: 0, T: tt, arc: d.arc, img: d.proj });
  } else {
    addFx({ k: 'shot', x: sx, y: sy, x1: t.x + (Math.random() - .5) * 6, y1: t.y + (t.def.kind === 'air' ? -16 : 0) + (Math.random() - .5) * 6, t: 0, life: .09, big: d.wc === 'cannon' });
    if (d.wc === 'cannon') addFx({ k: 'boom', x: t.x, y: t.y, t: 0, life: .35, r: 9 });
    damage(t, d, src);
  }
}
function updateProj(p, dt) {
  p.t += dt;
  if (p.t < p.T) return;
  p.done = true;
  const d = p.def;
  if (d.splash) {
    const R = d.splash * CELL;
    addFx({ k: 'boom', x: p.x1, y: p.y1, t: 0, life: .5, r: R * .8, egg: d.proj === 'dt_grenade' });
    if (d.hit) snd(d.hit, .6, p.x1, p.y1);
    const src = G.byId.get(p.src) || { owner: p.owner, x: p.x0, y: p.y0 };
    for (const o of G.ents) {
      if (o.hp <= 0 || o.owner === p.owner || (o.def.kind === 'air' && !d.aa)) continue;
      const ed = edgeDist(p.x1, p.y1, o);
      if (ed <= R) damage(o, d, src, 1 - .5 * ed / R);
    }
  } else {
    const t = G.byId.get(p.tid);
    if (t && t.hp > 0) damage(t, d, G.byId.get(p.src) || { owner: p.owner, x: p.x0, y: p.y0 });
  }
}
function damage(t, d, src, f = 1) {
  const arm = t.bldg ? 'bldg' : t.def.armor;
  let mult = d.vs && t.def.armorC ? (d.vs[t.def.armorC] ?? 100) / 100 : (VS[d.wc] || VS.small)[arm];
  if (src.def && src.def.fac === 'dt' && src.def.kind === 'inf') for (const h of G.heroes || []) if (h.def.aura === 'dmg' && h.owner === src.owner && h !== src && dist(h.x, h.y, src.x, src.y) < 4 * CELL) { mult *= 1.15; break; }
  t.hp -= d.dmg * mult * f;
  t.hitT = .15;
  if (t.hp <= 0) { G.players[src.owner] && G.players[src.owner].killed++; return; }
  // the victim fights back if it was minding its own business
  if (t.unit && !t.def.harv && (t.order.t === 'idle' || t.order.t === 'guard') && src.id && G.byId.get(src.id)) {
    t.order = { t: 'attack', id: src.id, auto: true, ox: t.x, oy: t.y }; t.target = src;
  }
  const vp = G.players[t.owner];
  if (t.bldg && !vp.ai && G.t - (vp.alarmT || -99) > 12) { vp.alarmT = G.t; notify(t.owner, 'Ta base est attaquée !', 'alarm'); }
  vp.underAttack = { x: t.x, y: t.y, t: G.t };
}

// ---------------------------------------------------------------- special powers
function chargePowers(p, dt) {
  const k = lowPower(p) ? .5 : 1;
  const sup = G.ents.find((e) => e.bldg && e.owner === p.id && e.hp > 0 && e.def.b === 'super' && e.built >= 1);
  p.superT = sup ? Math.min(sup.def.charge, p.superT + dt * k) : 0; p.superMax = sup ? sup.def.charge : 0; p.superName = sup ? sup.def.power2 : '';
  const rad = G.ents.find((e) => e.bldg && e.owner === p.id && e.hp > 0 && e.def.b === 'radar' && e.built >= 1);
  p.radarT = rad ? Math.min(rad.def.charge, p.radarT + dt * k) : 0; p.radarMax = rad ? rad.def.charge : 0; p.radarName = rad ? rad.def.power2 : '';
}
function usePower(p, kind, x, y) {
  if (kind === 'super') {
    if (!p.superMax || p.superT < p.superMax) return;
    p.superT = 0;
    (G.strikes = G.strikes || []).push({ owner: p.id, x, y, t: -2.5, fac: p.fac });
    for (const o of G.players) if (o.id !== p.id) notify(o.id, (p.fac === 'dt' ? 'Pluie d\'œufs' : 'Avalanche') + ' en approche !', 'alarm');
    notify(p.id, p.superName + ' lancée !');
  } else if (kind === 'radar') {
    if (!p.radarMax || p.radarT < p.radarMax) return;
    p.radarT = 0;
    if (p.fac === 'dt') { for (const u of G.ents) if (u.unit && u.owner === p.id && dist(u.x, u.y, x, y) < 5 * CELL) u.boostT = 20; snd('dtsel1', .8, x, y); }
    else { (G.reveals = G.reveals || []).push({ owner: p.id, x, y, r: 7 * CELL, until: G.t + 20 }); snd('alarm', .6, x, y); }
    addFx({ k: 'ring', x, y, t: 0, life: 1, r: (p.fac === 'dt' ? 5 : 7) * CELL, c: p.fac === 'dt' ? '#ffd34d' : '#bfe8ff' });
  }
}
function updateStrike(st, dt) {
  st.t += dt;
  if (st.t < 0) { if (Math.random() < .3) addFx({ k: 'boom', x: st.x + (Math.random() - .5) * 120, y: st.y + (Math.random() - .5) * 120, t: 0, life: .5, r: 6, egg: st.fac === 'dt', snow: st.fac === 'rd' }); return; }
  if (st.done) return;
  st.done = true;
  const R = 3.5 * CELL;
  for (let k = 0; k < 18; k++) addFx({ k: 'boom', x: st.x + (Math.random() - .5) * R * 2, y: st.y + (Math.random() - .5) * R * 2, t: -Math.random() * .8, life: .8, r: 22, egg: st.fac === 'dt', snow: st.fac === 'rd' });
  snd('bigcannon', 1, st.x, st.y); snd(st.fac === 'dt' ? 'eggsplat' : 'coconut', 1, st.x, st.y);
  const src = { owner: st.owner, x: st.x, y: st.y, def: {} };
  for (const o of G.ents) {
    if (o.hp <= 0 || o.owner === st.owner || o.def.kind === 'air') continue;
    const ed = edgeDist(st.x, st.y, o);
    if (ed > R) continue;
    damage(o, { dmg: o.def.hp * (o.bldg ? .55 : o.def.kind === 'inf' ? 1.2 : .7), wc: 'arc' }, src, 1 - .5 * ed / R);
  }
}

// ---------------------------------------------------------------- harvesting
function updateHarvester(u, dt) {
  const p = G.players[u.owner];
  if (u.order.t === 'move') {
    if (u.path && u.path.length) { followPath(u, dt); return; }
    u.order = { t: 'harvest' }; u.hstate = 'seek';
  }
  if (u.order.t !== 'harvest') u.order = { t: 'harvest' };
  const cap = 700;
  switch (u.hstate) {
    case null: case undefined: case 'seek': {
      if (u.carry >= cap) { u.hstate = 'return'; u.path = null; break; }
      const c = findResource(cellOf(u.x), cellOf(u.y), u);
      if (!c) { u.moving = false; if (u.carry > 0) u.hstate = 'return'; break; }
      u.rc = c; u.path = findPath(cellOf(u.x), cellOf(u.y), c[0], c[1]); u.hstate = 'goto';
      break;
    }
    case 'goto': {
      const [cx, cy] = u.rc;
      if (!G.res[idx(cx, cy)]) { u.hstate = 'seek'; break; }
      const dd = dist(u.x, u.y, cx * CELL + 12, cy * CELL + 12);
      if (dd < 6 || (dd < 16 && (!u.path || !u.path.length))) { u.hstate = 'harvest'; u.ht = 0; u.moving = false; break; }
      if (!u.path || !u.path.length) { stepTo(u, cx * CELL + 12, cy * CELL + 12, dt); if (u.stuck > 2) { u.stuck = 0; u.hstate = 'seek'; u.rc = null; } }
      else { followPath(u, dt); if (u.stuck > 2) { u.stuck = 0; u.hstate = 'seek'; u.rc = null; } }
      break;
    }
    case 'harvest': {
      u.moving = false;
      const i = idx(u.rc[0], u.rc[1]);
      const take = Math.min(G.res[i], 120 * dt, cap - u.carry);
      G.res[i] -= take; u.carry += take; G.resDirty.add(i);
      if (u.carry >= cap) u.hstate = 'return';
      else if (G.res[i] < 1) { G.res[i] = 0; u.hstate = 'seek'; }
      break;
    }
    case 'return': {
      const proc = nearestOwn(u, 'proc');
      if (!proc) { u.moving = false; break; }
      if (edgeDist(u.x, u.y, proc) < 26) { u.hstate = 'unload'; u.ut = 0; u.moving = false; u.path = null; break; }
      if (!u.path || !u.path.length || u.pathTo !== proc.id) {
        u.pathTo = proc.id;
        const dock = dockCell(proc, u);
        u.path = dock ? findPath(cellOf(u.x), cellOf(u.y), dock[0], dock[1]) : null;
        if (!u.path || !u.path.length) { u.retry = (u.retry || 0) + 1; if (u.retry > 3) { u.retry = 0; u.hstate = 'seek'; } }
      }
      if (u.path && u.path.length) { followPath(u, dt); if (u.stuck > 2) { u.stuck = 0; u.path = null; } }
      break;
    }
    case 'unload': {
      u.ut += dt;
      u.face = turn(u.face, 0, 4 * dt);
      const give = Math.min(u.carry, 350 * dt);
      u.carry -= give;
      p.money += give * (p.ai ? [0.75, 1, 1.35][G.diff] : 1);
      if (u.carry <= 0) { u.carry = 0; u.hstate = 'seek'; u.pathTo = null; }
      break;
    }
  }
}
function findResource(sx, sy, self) {
  // breadth-first search for the nearest resource cell that is reachable
  const seen = new Uint8Array(MW * MH), q = [[sx, sy]];
  seen[idx(sx, sy)] = 1;
  let head = 0;
  while (head < q.length && head < 4000) {
    const [x, y] = q[head++];
    if (G.res[idx(x, y)] > 0) {
      // avoid a cell another harvester is already on
      if (!G.ents.some((o) => o.unit && o.def.harv && o !== self && o.hp > 0 && o.rc && o.rc[0] === x && o.rc[1] === y && (o.hstate === 'harvest' || o.hstate === 'goto'))) return [x, y];
    }
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const X = x + dx, Y = y + dy;
      if (!inMap(X, Y) || seen[idx(X, Y)] || !passable(X, Y)) continue;
      seen[idx(X, Y)] = 1; q.push([X, Y]);
    }
  }
  return null;
}
// free cell next to a building, closest to the unit
function dockCell(b, u) {
  let best = null, bd = 1e9;
  for (let y = b.cy - 1; y <= b.cy + b.h; y++) for (let x = b.cx - 1; x <= b.cx + b.w; x++) {
    if (x >= b.cx && x < b.cx + b.w && y >= b.cy && y < b.cy + b.h) continue;
    if (!passable(x, y)) continue;
    const d = dist(u.x, u.y, x * CELL + 12, y * CELL + 12) + (y === b.cy + b.h ? -30 : 0);
    if (d < bd) { bd = d; best = [x, y]; }
  }
  return best;
}
function nearestOwn(u, role) {
  let best = null, bd = 1e9;
  for (const e of G.ents) if (e.bldg && e.owner === u.owner && e.hp > 0 && e.def.b === role) { const d = dist(u.x, u.y, e.x, e.y); if (d < bd) { bd = d; best = e; } }
  return best;
}

// ---------------------------------------------------------------- production
function queueFor(type) { const d = DEFS[type]; return d.b ? 'bldg' : d.from; }
function startBuild(p, type) {
  const d = DEFS[type];
  if (!reqMet(p.id, type)) return 'Il faut d\'abord : ' + reqName(p, d.req);
  if (d.hero && (G.ents.some((e) => e.owner === p.id && e.type === type && e.hp > 0) || (p.q[d.from] || []).some((i) => i.type === type))) return 'Un seul héros de ce type à la fois';
  if (d.max && G.ents.filter((e) => e.owner === p.id && e.type === type && e.hp > 0).length >= d.max) return 'Maximum atteint (' + d.max + ')';
  if (d.b) {
    if (!has(p.id, 'fact')) return 'Plus de bâtiment principal';
    if (d.wall) return 'wall';
    if (p.q.bldg) {
      if (p.q.bldg.type === type && p.q.bldg.ready && !p.q.bwait.length) return 'place';
      // another building is under way: this one waits its turn (up to 5 in the queue)
      if (p.q.bwait.length >= 5) return 'File d\'attente pleine';
      p.q.bwait.push(type);
      return 'queued';
    }
    p.q.bldg = { type, paid: 0, prog: 0, ready: false };
    return null;
  }
  if (!producerFor(p.id, type)) return 'Il faut d\'abord : ' + reqName(p, d.from);
  const q = p.q[d.from];
  if (q.length >= 8) return 'File d\'attente pleine';
  q.push({ type, paid: 0, prog: 0 });
  return null;
}
function reqName(p, role) { const t = ROLE_TYPE[p.fac][role]; return DEFS[t] ? DEFS[t].name : role; }
function cancelBuild(p, type) {
  const d = DEFS[type];
  if (d.b) {
    const w = p.q.bwait.lastIndexOf(type);
    if (w >= 0) { p.q.bwait.splice(w, 1); return true; }
    if (p.q.bldg && p.q.bldg.type === type) { p.money += p.q.bldg.paid; p.q.bldg = null; if (G.place && p.id === ME) endPlace(); return true; } return false; }
  const q = p.q[d.from];
  for (let i = q.length - 1; i >= 0; i--) if (q[i].type === type) { p.money += q[i].paid; q.splice(i, 1); return true; }
  return false;
}
function advance(p, item, dt) {
  const d = DEFS[item.type];
  const speed = (lowPower(p) ? .5 : 1) * (p.ai ? [0.8, 1, 1.15][G.diff] : 1);
  const step = dt * speed / d.time;
  const costStep = Math.min(d.cost - item.paid, d.cost * step);
  if (p.money < costStep) return false;
  p.money -= costStep; item.paid += costStep;
  item.prog = Math.min(1, item.prog + step);
  return item.prog >= 1;
}
function nextBuilding(p) {
  // the next queued building starts once the previous one is placed (or cancelled)
  while (!p.q.bldg && p.q.bwait.length) {
    const t = p.q.bwait.shift();
    if (reqMet(p.id, t)) p.q.bldg = { type: t, paid: 0, prog: 0, ready: false };
  }
}
function updateProduction(p, dt) {
  if (!has(p.id, 'fact')) p.q.bwait.length = 0;
  nextBuilding(p);
  if (p.q.bldg && !p.q.bldg.ready) {
    if (!has(p.id, 'fact')) { p.q.bldg = null; }
    else if (advance(p, p.q.bldg, dt)) { p.q.bldg.ready = true; if (!p.ai) notify(p.id, DEFS[p.q.bldg.type].name + ' prêt : glisse son icône sur la carte', 'crackers'); }
  }
  for (const role of ['barr', 'weap', 'air']) {
    const q = p.q[role];
    if (!q.length) continue;
    const prod = G.ents.find((e) => e.bldg && e.owner === p.id && e.hp > 0 && e.def.b === role && e.built >= 1);
    if (!prod) continue;
    if (advance(p, q[0], dt)) {
      const it = q.shift();
      const ex = prod.cx + (prod.w >> 1), ey = prod.cy + prod.h;
      const c = DEFS[it.type].kind === 'air' ? [ex, prod.cy + (prod.h >> 1)] : nearestFree(ex, ey, 5) || [ex, ey];
      const u = spawnUnit(it.type, p.id, c[0] * CELL + 12, c[1] * CELL + 12);
      u.face = 0;
      if (!u.def.harv) {
        const rally = p.rally || [ex, ey + 2];
        orderMove([u], rally[0] * CELL + 12, rally[1] * CELL + 12, false);
        if (p.id === ME) voice(u, 'sel');
      }
    }
  }
}
function canPlace(p, type, cx, cy) {
  const d = DEFS[type];
  for (let y = 0; y < d.h; y++) for (let x = 0; x < d.w; x++) {
    const X = cx + x, Y = cy + y;
    if (!inMap(X, Y) || X < 1 || Y < 1 || X >= MW - 1 || Y >= MH - 1) return false;
    if (G.terrain[idx(X, Y)] !== 0 || G.occ[idx(X, Y)] || G.res[idx(X, Y)] > 0) return false;
    if (p.id === ME && G.vis[idx(X, Y)] === 0) return false;
  }
  // close to an own building (4 cells)
  for (const e of G.ents) if (e.bldg && e.owner === p.id && e.hp > 0) {
    if (cx <= e.cx + e.w + 3 && cx + d.w >= e.cx - 3 && cy <= e.cy + e.h + 3 && cy + d.h >= e.cy - 3) {
      // no unit standing on it
      for (const u of G.ents) if (u.unit && u.hp > 0 && cellOf(u.x) >= cx && cellOf(u.x) < cx + d.w && cellOf(u.y) >= cy && cellOf(u.y) < cy + d.h) return false;
      return true;
    }
  }
  return false;
}
function placeBuilding(p, cx, cy) {
  const it = p.q.bldg;
  if (!it || !it.ready || !canPlace(p, it.type, cx, cy)) return false;
  const b = spawnBuilding(it.type, p.id, cx, cy);
  p.q.bldg = null;
  if (b.def.b === 'proc') {
    // a free harvester comes with every refinery
    const h = spawnUnit(p.fac + '_harv', p.id, (cx + 1) * CELL + 12, (cy + 3) * CELL + 12);
    h.face = 0;
  }
  if (p.id === ME) snd('catapult', .6);
  return true;
}

// ---------------------------------------------------------------- computer player
const AI_PLAN = ['powr', 'barr', 'proc', 'powr', 'weap', 'tower', 'powr', 'radar', 'proc', 'tower', 'powr', 'air', 'tech', 'powr', 'tower', 'eco', 'super', 'powr', 'tower'];
// what the computer trains, by building and by game stage
const AI_UNITS = {
  dt: { barr: ['dt_chick', 'dt_chicken', 'dt_chicken', 'dt_grenadier', 'dt_grenadier', 'dt_motherhen', 'dt_dragonrooster', 'dt_dragonrooster', 'dt_schweppes', 'dt_dongtaorhlelas'],
        weap: ['dt_scooter', 'dt_tractor', 'dt_tractor', 'dt_ricetruck', 'dt_firecrackerlauncher', 'dt_eggcatapult', 'dt_criminal'],
        air: ['dt_chickcopter', 'dt_chickcopter', 'dt_chickcannon'] },
  rd: { barr: ['rd_scout', 'rd_guard', 'rd_guard', 'rd_acorn', 'rd_acorn', 'rd_herbalist', 'rd_driller', 'rd_driller', 'rd_greatwhistler'],
        weap: ['rd_ram', 'rd_stump', 'rd_stump', 'rd_woodtank', 'rd_conecatapult'],
        air: ['rd_flyingsquirrel', 'rd_flyingsquirrel', 'rd_squadron'] },
};
function runAI(p, dt) {
  const s = p.aiState;
  s.tick -= dt;
  if (s.tick > 0) return;
  s.tick = .8;
  const id = p.id, fac = p.fac;
  if (!has(id, 'fact') && !G.ents.some((e) => e.bldg && e.owner === id)) return;
  // buildings
  if (!p.q.bldg && has(id, 'fact')) {
    let role = null;
    const count = (r) => G.ents.filter((e) => e.bldg && e.owner === id && e.def.b === r).length;
    // rebuild lost essentials first, then follow the plan
    if (lowPower(p) || p.power - p.powerUse < 10) role = 'powr';
    else if (!count('proc') && count('powr')) role = 'proc';
    else if (!count('barr') && count('powr')) role = 'barr';
    else if (s.buildIdx < AI_PLAN.length) role = AI_PLAN[s.buildIdx];
    else if (G.t > 400 && count('tower') < 6 && p.money > 2500) role = 'tower';
    if (role) {
      let t = role === 'eco' ? (fac === 'dt' ? 'dt_goldmine' : 'rd_proc') : ROLE_TYPE[fac][role];
      if (role === 'tower' && Math.random() < .5) t = fac === 'dt' ? pick(['dt_mortar', 'dt_firecracker', 'dt_nest']) : pick(['rd_conelauncher', 'rd_perch']);
      if (role === 'powr' && reqMet(id, fac + '_bigpowr') && Math.random() < .5) t = fac + '_bigpowr';
      if (reqMet(id, t) && p.money > DEFS[t].cost * .4) { if (startBuild(p, t) === null && role === AI_PLAN[s.buildIdx]) s.buildIdx++; }
      else if (!reqMet(id, t) && role === AI_PLAN[s.buildIdx]) s.buildIdx++;
    }
  }
  if (p.q.bldg && p.q.bldg.ready) aiPlace(p);
  // units
  const mine = G.ents.filter((e) => e.unit && e.owner === id && e.hp > 0);
  const harvs = mine.filter((e) => e.def.harv).length, procs = G.ents.filter((e) => e.bldg && e.owner === id && e.def.b === 'proc').length;
  const harvType = fac + '_harv';
  if (harvs < Math.min(procs * 2, 3) && p.q.weap.length === 0 && producerFor(id, harvType)) startBuild(p, harvType);
  // keep money for the base plan before spending on troops
  const saving = s.buildIdx < 6 && !p.q.bldg && p.money < 3200;
  const tryTrain = (role, n, minMoney) => {
    if (saving || p.q[role].length >= n || p.money < minMoney) return;
    const list = AI_UNITS[fac][role];
    for (let k = 0; k < 4; k++) { const t = pick(list); if (startBuild(p, t) === null) return; }
  };
  tryTrain('barr', p.money > 1500 ? 2 : 1, 0);
  tryTrain('weap', 2, 1300);
  tryTrain('air', 1, 2200);
  // special powers
  if (p.superMax && p.superT >= p.superMax) { const tg = enemyTarget(p, true); if (tg) usePower(p, 'super', tg.x, tg.y); }
  if (p.radarMax && p.radarT >= p.radarMax && s.wave > 0) {
    if (fac === 'dt') { const a = mine.find((e) => e.order.t === 'amove' || e.order.t === 'attack'); if (a) usePower(p, 'radar', a.x, a.y); }
    else { const tg = enemyTarget(p); if (tg) usePower(p, 'radar', tg.x, tg.y); }
  }
  // army
  const army = mine.filter((e) => !e.def.harv);
  const idle = army.filter((e) => e.order.t === 'idle');
  // defend
  if (p.underAttack && G.t - p.underAttack.t < 4) {
    const near = idle.filter((e) => dist(e.x, e.y, p.underAttack.x, p.underAttack.y) < 18 * CELL);
    if (near.length) orderMove(near, p.underAttack.x, p.underAttack.y, true);
  }
  // attack in waves
  s.next -= .8;
  const waveSize = [4, 6, 8][G.diff] + s.wave * 2;
  const firstWave = [330, 230, 160][G.diff];
  if (G.t > firstWave && idle.length >= waveSize && s.next <= 0) {
    const target = enemyTarget(p);
    if (target) { orderMove(idle, target.x, target.y, true); s.wave++; s.next = [70, 50, 35][G.diff]; }
  }
  // stragglers that ended an attack far from home go back
  for (const e of idle) if (dist(e.x, e.y, p.home[0] * CELL, p.home[1] * CELL) > 26 * CELL && Math.random() < .05) {
    const tg = enemyTarget(p); if (tg) orderMove([e], tg.x, tg.y, true);
  }
}
function ringFree(cx, cy, w, h) {
  for (let y = cy - 1; y <= cy + h; y++) for (let x = cx - 1; x <= cx + w; x++) {
    if (x >= cx && x < cx + w && y >= cy && y < cy + h) continue;
    if (!inMap(x, y) || G.occ[idx(x, y)]) return false;
  }
  return true;
}
function enemyTarget(p, crowd) {
  let best = null, bd = 1e9;
  if (crowd) { // the enemy building with the most neighbours
    for (const e of G.ents) if (e.owner !== p.id && e.hp > 0 && e.bldg) { const n = -G.ents.filter((o) => o.owner === e.owner && o.hp > 0 && dist(o.x, o.y, e.x, e.y) < 4 * CELL).length; if (n < bd) { bd = n; best = e; } }
    return best;
  }
  for (const e of G.ents) if (e.owner !== p.id && e.hp > 0 && e.bldg) { const d = dist(e.x, e.y, p.home[0] * CELL, p.home[1] * CELL); if (d < bd) { bd = d; best = e; } }
  return best;
}
function aiPlace(p) {
  const t = p.q.bldg.type, d = DEFS[t];
  const [hx, hy] = p.home;
  const towards = G.players.find((o) => o.id !== p.id).home;
  const tries = [];
  for (let r = 3; r < 14; r++) for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) {
    if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
    const cx = hx + dx, cy = hy + dy;
    if (canPlace(p, t, cx, cy) && (d.b === 'tower' || ringFree(cx, cy, d.w, d.h))) {
      let score = r;
      if (d.b === 'tower') score = -dist(cx, cy, hx + (towards[0] - hx) * .2, hy + (towards[1] - hy) * .2) * -1;
      tries.push([score, cx, cy]);
    }
  }
  if (!tries.length) { if (Math.random() < .1) { cancelBuild(p, t); } return; }
  tries.sort((a, b) => a[0] - b[0]);
  const [, cx, cy] = tries[d.b === 'tower' ? 0 : Math.min(tries.length - 1, (Math.random() * 3) | 0)];
  placeBuilding(p, cx, cy);
}

// ---------------------------------------------------------------- vision (player 0)
function updateVision() {
  const V = G.vis;
  for (let i = 0; i < V.length; i++) if (V[i] === 2) V[i] = 1;
  for (const e of G.ents) {
    if (e.owner !== ME || e.hp <= 0) continue;
    const r = e.def.sight, cx = e.x / CELL, cy = e.y / CELL, r2 = r * r;
    for (let y = Math.floor(cy - r); y <= cy + r; y++) for (let x = Math.floor(cx - r); x <= cx + r; x++) {
      if (!inMap(x, y)) continue;
      if ((x + .5 - cx) ** 2 + (y + .5 - cy) ** 2 <= r2) V[idx(x, y)] = 2;
    }
  }
  for (const rv of G.reveals || []) {
    if (rv.owner !== ME) continue;
    const r = rv.r / CELL, cx = rv.x / CELL, cy = rv.y / CELL;
    for (let y = Math.floor(cy - r); y <= cy + r; y++) for (let x = Math.floor(cx - r); x <= cx + r; x++) if (inMap(x, y) && (x + .5 - cx) ** 2 + (y + .5 - cy) ** 2 <= r * r) V[idx(x, y)] = 2;
  }
}
const visibleTo0 = (e) => e.owner === ME || !(G.guest ? e.hid : hiddenFrom(e, ME)) && ( G.vis[idx(cellOf(e.x), cellOf(e.y))] === 2 || (e.bldg && G.vis[idx(e.cx, e.cy)] >= 1));

function checkEnd() {
  if (G.over) return;
  if (G.demo) { if (G.players.some((p) => !G.ents.some((e) => e.owner === p.id && e.bldg && e.hp > 0))) G.over = true; return; }
  for (const p of G.players) if (!G.ents.some((e) => e.owner === p.id && e.bldg && e.hp > 0)) p.alive = false;
  if (!G.players[1].alive || !G.players[0].alive) {
    G.over = true;
    G.winner = G.players[0].alive ? 0 : 1;
    if (NET && NET.role === 'host') sendSnap(true);
    showEnd(G.winner === ME);
  }
}
function showEnd(win, text) {
  setTimeout(() => {
    $('#end-title').textContent = win ? 'Victoire !' : 'Défaite…';
    const p = G.players[ME];
    $('#end-text').textContent = text || ((win ? 'La base ennemie est rasée. ' : 'Ta base est tombée. ') + `Ennemis détruits : ${p.killed} — pertes : ${p.lost} — durée : ${Math.floor(G.t / 60)} min ${String(Math.floor(G.t % 60)).padStart(2, '0')}`);
    $('#end').classList.remove('hidden');
    snd(win ? 'crackers' : 'alarm', 1);
  }, 1500);
}

// ---------------------------------------------------------------- rendering
function resize() {
  DPR = Math.min(window.devicePixelRatio || 1, 2);
  VW = window.innerWidth; VH = window.innerHeight;
  canvas.width = VW * DPR; canvas.height = VH * DPR;
  mini.width = MW * 2; mini.height = MH * 2;
}
function viewW() { return VW - sideWidth(); }  // sidebar on the right
// ---- sidebar size: drag the tab on its edge to resize, tap it to fold the sidebar away
let SIDE_W = 220, sideOpen = true;
try { const v = JSON.parse(localStorage.getItem('coq-side') || 'null'); if (v) { SIDE_W = v.w; sideOpen = v.open; } } catch (e) {}
function sideMax() { return Math.max(160, Math.min(440, (window.innerWidth || 800) * .5)); }
function sideWidth() { return sideOpen ? clamp(SIDE_W, 170, sideMax()) : 0; }
function applySide() {
  const w = sideWidth();
  document.documentElement.style.setProperty('--side', w + 'px');
  $('#side').classList.toggle('closed', !sideOpen);
  // a wider panel shows more buildings per row; the pictures keep about the same size
  $('#items').style.gridTemplateColumns = `repeat(${Math.max(2, Math.floor((w - 12) / 96))}, 1fr)`;
  $('#side-handle').textContent = sideOpen ? '›' : '‹';
  try { localStorage.setItem('coq-side', JSON.stringify({ w: SIDE_W, open: sideOpen })); } catch (e) {}
  if (G) clampCam();
}
(() => {
  const h = $('#side-handle');
  let st = null;
  h.addEventListener('pointerdown', (ev) => { ev.preventDefault(); h.setPointerCapture(ev.pointerId); st = { x: ev.clientX, w: sideWidth() || 120, moved: false }; });
  h.addEventListener('pointermove', (ev) => {
    if (!st) return;
    const dx = st.x - ev.clientX;
    if (Math.abs(dx) > 6) st.moved = true;
    if (st.moved) { sideOpen = true; SIDE_W = clamp(st.w + dx, 120, sideMax()); applySide(); }
  });
  const up = () => { if (st && !st.moved) { sideOpen = !sideOpen; applySide(); } st = null; };
  h.addEventListener('pointerup', up); h.addEventListener('pointercancel', () => { st = null; });
  applySide();
})();
function centerOn(x, y) { G.cam.x = x - viewW() / 2 / G.cam.z; G.cam.y = y - VH / 2 / G.cam.z; clampCam(); }
function clampCam() {
  const z = G.cam.z;
  G.cam.x = clamp(G.cam.x, -40 / z, MW * CELL - viewW() / z + 40 / z);
  G.cam.y = clamp(G.cam.y, -60 / z, MH * CELL - VH / z + 40 / z);
}
const toWorld = (sx, sy) => [G.cam.x + sx / G.cam.z, G.cam.y + sy / G.cam.z];
function onScreen(x, y, m) { const c = G.cam; return x > c.x - m && y > c.y - m && x < c.x + viewW() / c.z + m && y < c.y + VH / c.z + m; }
// internal angles: atan2(dx, dy), 0 = facing down the screen; sprite frames: 0 = north, counter-clockwise
function facingIndex(a, n) { return ((Math.round((a + Math.PI) / (2 * Math.PI) * n) % n) + n) % n; }
function frameXY(m, f) { return [(f % m.cols) * m.fw, ((f / m.cols) | 0) * m.fh]; }
function drawFrame(name, team, f, x, y, scale = 1) {
  const m = META[name];
  if (!m) return;
  const [fx, fy] = frameXY(m, f);
  const img = team === null ? IMG[name] : tinted(name, team);
  ctx.drawImage(img, fx, fy, m.fw, m.fh, Math.round(x - m.fw * scale / 2 + m.off[0]), Math.round(y - m.fh * scale / 2 + m.off[1]), m.fw * scale, m.fh * scale);
}
function seq(name, s) { const m = META[name]; return m && m.seq[s]; }

function render() {
  const z = G.cam.z;
  ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
  ctx.imageSmoothingEnabled = false;
  ctx.fillStyle = '#000'; ctx.fillRect(0, 0, VW, VH);
  ctx.setTransform(DPR * z, 0, 0, DPR * z, -G.cam.x * z * DPR, -G.cam.y * z * DPR);
  ctx.drawImage(terrainCanvas, 0, 0);
  // resources
  const x0 = Math.max(0, Math.floor(G.cam.x / CELL)), y0 = Math.max(0, Math.floor(G.cam.y / CELL));
  const x1 = Math.min(MW - 1, Math.ceil((G.cam.x + viewW() / z) / CELL)), y1 = Math.min(MH - 1, Math.ceil((G.cam.y + VH / z) / CELL));
  for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
    const a = G.res[idx(x, y)];
    if (!a || G.vis[idx(x, y)] === 0) continue;
    drawResource(x, y, a);
  }
  drawWater(x0, y0, x1, y1);
  drawDecals();
  // placement preview
  if (G.place && G.place.cx !== undefined) {
    const d = DEFS[G.place.type], ok = canPlace(G.players[ME], G.place.type, G.place.cx, G.place.cy);
    ctx.globalAlpha = .55;
    drawFrame(d.img || G.place.type, 0, 0, (G.place.cx + d.w / 2) * CELL, (G.place.cy + d.h / 2) * CELL);
    ctx.globalAlpha = 1;
    for (let y = 0; y < d.h; y++) for (let x = 0; x < d.w; x++) {
      const X = G.place.cx + x, Y = G.place.cy + y, good = inMap(X, Y) && G.terrain[idx(X, Y)] === 0 && !G.occ[idx(X, Y)] && !G.res[idx(X, Y)];
      ctx.fillStyle = ok ? 'rgba(80,255,80,.3)' : good ? 'rgba(255,200,60,.3)' : 'rgba(255,60,60,.4)';
      ctx.fillRect(X * CELL + 1, Y * CELL + 1, CELL - 2, CELL - 2);
    }
  }
  // corpses
  for (const f of G.fx) if (f.k === 'corpse') {
    const s = seq(f.type, 'die1'); if (!s) continue;
    if (G.vis[idx(cellOf(f.x), cellOf(f.y))] !== 2) continue;
    ctx.globalAlpha = f.t > 1.1 ? Math.max(0, (1.6 - f.t) * 2) : 1;
    drawFrame(f.type, f.owner, s[0] + Math.min(s[1] - 1, (f.t * 10) | 0), f.x, f.y);
    ctx.globalAlpha = 1;
  }
  // entities, sorted by y
  const list = G.ents.filter((e) => e.hp > 0 && onScreen(e.x, e.y, 80) && visibleTo0(e)).sort((a, b) => (a.bldg ? (a.cy + a.h) * CELL - 12 : a.y) - (b.bldg ? (b.cy + b.h) * CELL - 12 : b.y));
  for (const e of list) if (e.bldg) drawBuilding(e); else drawUnit(e);
  // smoke from damaged buildings, dust behind vehicles
  for (const e of list) {
    if (e.bldg && e.built >= 1 && e.hp < e.def.hp * .5 && Math.random() < FDT * (e.hp < e.def.hp * .25 ? 9 : 4)) {
      const x = (e.cx + .3 + Math.random() * (e.w - .6)) * CELL, y = (e.cy + .3 + Math.random() * (e.h - .6)) * CELL;
      part({ x, y, vx: 3 + Math.random() * 4, vy: -12 - Math.random() * 8, life: 1.6 + Math.random(), size: 3, grow: 6, c: [55, 52, 50], kind: 'puff', a: .5 });
      if (e.hp < e.def.hp * .25) part({ x, y: y + 4, vy: -14, life: .45, size: 3 + Math.random() * 2, grow: -4, c: [255, 140, 40], kind: 'fire' });
    } else if (e.unit && e.moving && e.def.kind === 'veh' && Math.random() < FDT * 6) {
      part({ x: e.x - Math.sin(e.face) * 8, y: e.y - Math.cos(e.face) * 8 + 4, vx: (Math.random() - .5) * 6, vy: -4, life: .7, size: 2.5, grow: 5, c: [160, 140, 105], kind: 'puff', a: .3 });
    }
  }
  // selection marks & health bars
  for (const e of G.sel) if (e.hp > 0) drawSelection(e);
  for (const e of list) if (e.hp < e.def.hp && !G.sel.includes(e) && (e.hitT > 0 || e.bldg)) drawHealth(e);
  // projectiles
  for (const p of G.proj) {
    const k = p.t / p.T, x = p.x0 + (p.x1 - p.x0) * k, y = p.y0 + (p.y1 - p.y0) * k - (p.arc ? Math.sin(k * Math.PI) * Math.min(80, dist(p.x0, p.y0, p.x1, p.y1) * .45) : 0);
    if (G.vis[idx(cellOf(x), cellOf(y))] !== 2) continue;
    if (p.img && META[p.img]) drawFrame(p.img, null, 0, x, y, p.def.projScale ? p.def.projScale * .6 : .6);
    else { ctx.fillStyle = '#ffe9a0'; ctx.fillRect(x - 1.5, y - 1.5, 3, 3); }
  }
  // effects
  for (const f of G.fx) {
    if (f.t < 0 || f.k === 'corpse') continue;
    if (!f.sp) {
      f.sp = 1;
      if (f.k === 'boom') spawnBoom(f);
      else if (f.k === 'shot') { part({ x: f.x, y: f.y, life: .07, size: f.big ? 5 : 2.5, c: [255, 230, 150], kind: 'flash' }); for (let k = 0; k < (f.big ? 4 : 2); k++) part({ x: f.x1, y: f.y1, vx: (Math.random() - .5) * 60, vy: -Math.random() * 50, g: 150, life: .25, size: 1, c: [255, 220, 140], kind: 'spark' }); }
      else if (f.k === 'spark') for (let k = 0; k < 4; k++) part({ x: f.x, y: f.y, vx: (Math.random() - .5) * 50, vy: -20 - Math.random() * 30, g: 140, life: .4, size: 1, c: [140, 220, 255], kind: 'spark' });
    }
    if (G.vis[idx(cellOf(f.x), cellOf(f.y))] !== 2) continue;
    if (f.k === 'shot') {
      // tracer: a short bright streak travelling to the target
      const k = Math.min(1, f.t / f.life), tx = f.x + (f.x1 - f.x) * k, ty = f.y + (f.y1 - f.y) * k, bx = f.x + (f.x1 - f.x) * Math.max(0, k - .45), by = f.y + (f.y1 - f.y) * Math.max(0, k - .45);
      ctx.strokeStyle = f.big ? 'rgba(255,225,130,.95)' : 'rgba(255,250,205,.9)'; ctx.lineWidth = f.big ? 2.2 : 1.1; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(bx, by); ctx.lineTo(tx, ty); ctx.stroke();
    } else if (f.k === 'boom') {
      const k = f.t / f.life;
      if (f.snow) { ctx.fillStyle = `rgba(240,248,255,${(1 - k) * .8})`; ctx.beginPath(); ctx.arc(f.x, f.y, f.r * (.5 + k * .6), 0, 7); ctx.fill(); }
      else if (f.egg) { ctx.fillStyle = `rgba(255,246,215,${(1 - k) * .8})`; ctx.beginPath(); ctx.arc(f.x, f.y, f.r * (.4 + k * .5), 0, 7); ctx.fill(); ctx.fillStyle = `rgba(255,200,40,${1 - k})`; ctx.beginPath(); ctx.arc(f.x, f.y, f.r * .3, 0, 7); ctx.fill(); }
      else if (!f.dust) { const g2 = ctx.createRadialGradient(f.x, f.y, 0, f.x, f.y, f.r * (.5 + k * .5)); g2.addColorStop(0, `rgba(255,240,180,${(1 - k) * .9})`); g2.addColorStop(.5, `rgba(255,${150 - 90 * k},40,${(1 - k) * .7})`); g2.addColorStop(1, 'rgba(120,40,10,0)'); ctx.fillStyle = g2; ctx.beginPath(); ctx.arc(f.x, f.y, f.r * (.5 + k * .5), 0, 7); ctx.fill(); }
    } else if (f.k === 'ring') {
      const k = f.t / f.life;
      ctx.strokeStyle = f.c; ctx.globalAlpha = 1 - k; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.arc(f.x, f.y, f.r * (.3 + k * .7), 0, 7); ctx.stroke(); ctx.globalAlpha = 1;
    } else if (f.k === 'coin') {
      const k = f.t / f.life;
      ctx.fillStyle = `rgba(255,215,60,${1 - k})`; ctx.beginPath(); ctx.arc(f.x, f.y - k * 14, 2.5, 0, 7); ctx.fill();
    } else if (f.k === 'mark') {
      const k = f.t / f.life;
      ctx.strokeStyle = f.c; ctx.globalAlpha = 1 - k; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.ellipse(f.x, f.y, 12 * (1 - k) + 3, (12 * (1 - k) + 3) * .55, 0, 0, 7); ctx.stroke();
      ctx.beginPath(); ctx.ellipse(f.x, f.y, 6 * (1 - k) + 2, (6 * (1 - k) + 2) * .55, 0, 0, 7); ctx.stroke(); ctx.globalAlpha = 1;
    }
  }
  updateParts();
  drawParts();
  drawFog();
  // selection box
  ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
  if (input.box) {
    const b = input.box;
    ctx.strokeStyle = '#fff'; ctx.lineWidth = 1; ctx.setLineDash([4, 3]);
    ctx.strokeRect(Math.min(b.x0, b.x1), Math.min(b.y0, b.y1), Math.abs(b.x1 - b.x0), Math.abs(b.y1 - b.y0));
    ctx.setLineDash([]);
  }
  if (input.longT && !input.box) {
    const k = clamp((performance.now() - input.longT) / LONG, 0, 1);
    ctx.strokeStyle = 'rgba(255,255,255,.8)'; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.arc(input.sx, input.sy, 26, -Math.PI / 2, -Math.PI / 2 + k * 2 * Math.PI); ctx.stroke();
  }
}
// ---------------------------------------------------------------- particles, scorch marks, smoke (drawing only)
let FDT = 1 / 60;
function part(o) { if (G.parts.length < 450) G.parts.push(Object.assign({ t: 0, vx: 0, vy: 0, g: 0, drag: 1.5 }, o)); }
function spawnBoom(f) {
  const r = f.r || 10, R = Math.random;
  if (f.snow) { for (let k = 0; k < r * .9; k++) part({ x: f.x, y: f.y, vx: (R() - .5) * r * 5, vy: (R() - .8) * r * 4, g: 40, life: .8 + R() * .5, size: 1.5 + R() * 2, c: [235, 245, 255], kind: 'dot' }); return; }
  if (f.egg) {
    for (let k = 0; k < r * .7; k++) part({ x: f.x, y: f.y, vx: (R() - .5) * r * 6, vy: (R() - .9) * r * 5, g: 120, life: .5 + R() * .3, size: 1.5 + R() * 1.5, c: R() < .5 ? [255, 214, 60] : [255, 250, 235], kind: 'dot' });
    if (r > 8) G.decals.push({ x: f.x, y: f.y, r: r * .6, t: 0, egg: true });
    return;
  }
  if (f.dust) { for (let k = 0; k < 6; k++) part({ x: f.x + (R() - .5) * 10, y: f.y, vx: (R() - .5) * 20, vy: -8 - R() * 10, life: 1 + R(), size: 5 + R() * 5, grow: 8, c: [150, 130, 100], kind: 'puff', a: .45 }); return; }
  // fire ball, sparks, smoke, debris
  part({ x: f.x, y: f.y, life: .18, size: r * 1.3, c: [255, 245, 200], kind: 'flash' });
  for (let k = 0; k < r * .6; k++) part({ x: f.x, y: f.y, vx: (R() - .5) * r * 9, vy: (R() - .5) * r * 9 - 10, life: .25 + R() * .3, size: 2 + R() * r * .35, grow: -3, c: [255, 120 + R() * 100, 30], kind: 'fire' });
  for (let k = 0; k < r * .5; k++) part({ x: f.x, y: f.y, vx: (R() - .5) * r * 14, vy: -R() * r * 12, g: 160, life: .35 + R() * .3, size: 1, c: [255, 220, 120], kind: 'spark' });
  for (let k = 0; k < r * .35; k++) part({ x: f.x + (R() - .5) * r, y: f.y + (R() - .5) * r * .5, vx: (R() - .5) * 14, vy: -10 - R() * 14, life: 1.2 + R() * 1.2, size: r * .35 + R() * 4, grow: r * .5, c: [70, 64, 58], kind: 'puff', a: .55 });
  if (r >= 14) for (let k = 0; k < 4; k++) part({ x: f.x, y: f.y, vx: (R() - .5) * 90, vy: -40 - R() * 60, g: 220, life: .7, size: 2, c: [60, 45, 30], kind: 'dot' });
  if (r >= 9) G.decals.push({ x: f.x, y: f.y, r: r * .8, t: 0 });
  if (G.decals.length > 90) G.decals.shift();
}
function updateParts() {
  const dt = FDT;
  for (const p of G.parts) {
    p.t += dt; p.vy += p.g * dt; p.vx -= p.vx * p.drag * dt; p.vy -= p.vy * p.drag * dt * (p.g ? .2 : 1);
    p.x += p.vx * dt; p.y += p.vy * dt; if (p.grow) p.size = Math.max(.5, p.size + p.grow * dt);
  }
  G.parts = G.parts.filter((p) => p.t < p.life);
  for (const d of G.decals) d.t += dt;
  if (G.decals.length && G.decals[0].t > 60) G.decals.shift();
}
function drawParts() {
  ctx.save();
  for (const p of G.parts) {
    if (G.vis[idx(cellOf(p.x), cellOf(p.y))] !== 2) continue;
    const k = p.t / p.life, [r, g, b] = p.c;
    if (p.kind === 'flash') { ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = `rgba(${r},${g},${b},${(1 - k) * .9})`; ctx.beginPath(); ctx.arc(p.x, p.y, p.size * (1 - k * .3), 0, 7); ctx.fill(); ctx.globalCompositeOperation = 'source-over'; }
    else if (p.kind === 'fire') { ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = `rgba(${r},${g | 0},${b},${(1 - k) * .85})`; ctx.beginPath(); ctx.arc(p.x, p.y, p.size, 0, 7); ctx.fill(); ctx.globalCompositeOperation = 'source-over'; }
    else if (p.kind === 'spark') { ctx.fillStyle = `rgba(${r},${g},${b},${1 - k})`; ctx.fillRect(p.x, p.y, 1.2, 1.2); }
    else if (p.kind === 'puff') { ctx.fillStyle = `rgba(${r},${g},${b},${(p.a || .5) * (1 - k)})`; ctx.beginPath(); ctx.arc(p.x, p.y, p.size, 0, 7); ctx.fill(); }
    else { ctx.fillStyle = `rgba(${r},${g},${b},${1 - k * k})`; ctx.beginPath(); ctx.arc(p.x, p.y, p.size, 0, 7); ctx.fill(); }
  }
  ctx.restore();
}
function drawDecals() {
  for (const d of G.decals) {
    if (G.vis[idx(cellOf(d.x), cellOf(d.y))] === 0) continue;
    const a = Math.min(1, (60 - d.t) / 10) * (d.egg ? .5 : .38);
    const gr = ctx.createRadialGradient(d.x, d.y, 0, d.x, d.y, d.r);
    gr.addColorStop(0, d.egg ? `rgba(250,215,90,${a})` : `rgba(25,20,15,${a})`); gr.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = gr; ctx.beginPath(); ctx.arc(d.x, d.y, d.r, 0, 7); ctx.fill();
  }
}
function drawResource(x, y, a) {
  const px = x * CELL, py = y * CELL, n = Math.min(5, 1 + (a / 140) | 0);
  const rice = G.players[ME].fac === 'dt';
  const R = rng(x * 131 + y * 7);
  // soft irregular patch rather than a square
  ctx.fillStyle = rice ? 'rgba(150,170,70,.35)' : 'rgba(120,90,50,.3)';
  ctx.beginPath(); ctx.ellipse(px + 12 + (R() - .5) * 4, py + 12 + (R() - .5) * 4, 11 + R() * 3, 9 + R() * 3, R() * 3, 0, 7); ctx.fill();
  for (let k = 0; k < n * 2; k++) {
    const ox = px + 3 + R() * 18, oy = py + 6 + R() * 15;
    if (rice) {
      ctx.strokeStyle = '#8fae3c'; ctx.lineWidth = .8; ctx.beginPath(); ctx.moveTo(ox, oy + 2); ctx.lineTo(ox + .5, oy - 4); ctx.stroke();
      ctx.fillStyle = '#f0cf55'; ctx.beginPath(); ctx.ellipse(ox + 1, oy - 5, 1.4, 2.6, .4, 0, 7); ctx.fill();
    } else {
      ctx.fillStyle = 'rgba(0,0,0,.2)'; ctx.beginPath(); ctx.ellipse(ox + .8, oy + 2, 2.4, 1, 0, 0, 7); ctx.fill();
      ctx.fillStyle = '#9a6427'; ctx.beginPath(); ctx.ellipse(ox, oy, 2.2, 2.8, 0, 0, 7); ctx.fill();
      ctx.fillStyle = '#5e3b15'; ctx.beginPath(); ctx.ellipse(ox, oy - 2.2, 2.6, 1.3, 0, 0, 7); ctx.fill();
    }
  }
}
function drawBuilding(e) {
  const name = e.def.img || e.type, m = META[name];
  const cx = (e.cx + e.w / 2) * CELL, cy = (e.cy + e.h / 2) * CELL;
  if (G.vis[idx(e.cx, e.cy)] !== 2 && e.owner !== ME && !visibleTo0(e)) return;
  let f = 0;
  if (e.def.wall) {
    // hedge / palisade: the 16 frames are the shapes for each set of neighbours (top 1, right 2, bottom 4, left 8),
    // not an animation
    const nb = (dx, dy) => { const X = e.cx + dx, Y = e.cy + dy; if (!inMap(X, Y)) return 0; const o = G.byId.get(G.occ[idx(X, Y)]); return o && o.type === e.type && o.hp > 0 ? 1 : 0; };
    const mask = nb(0, -1) | nb(1, 0) << 1 | nb(0, 1) << 2 | nb(-1, 0) << 3;
    const s = e.hp < e.def.hp / 2 && m.seq['damaged-idle'] ? m.seq['damaged-idle'] : m.seq.idle;
    f = s[0] + (mask % s[1]);
  }
  else if (e.built < 1) { const s = m.seq.make; f = s ? s[0] + Math.min(s[1] - 1, (e.built * s[1]) | 0) : 0; }
  else if (e.hp < e.def.hp / 2 && m.seq['damaged-idle']) f = m.seq['damaged-idle'][0];
  else if (m.seq.idle && m.seq.idle[1] > 1) f = m.seq.idle[0] + ((G.t * 8) | 0) % m.seq.idle[1];
  ctx.fillStyle = 'rgba(0,0,0,.18)'; ctx.fillRect(e.cx * CELL + 2, e.cy * CELL + 4, e.w * CELL, e.h * CELL);
  if (e.hitT > 0) { e.hitT -= 1 / 60; ctx.filter = 'brightness(1.6)'; }
  if (e.owner === ME && e.def.stealth && !(e.revealT > 0)) ctx.globalAlpha = .6;
  drawFrame(name, e.owner, f, cx, cy);
  // defence towers: turret turned towards the target
  if (e.built >= 1 && m.seq.turret) { const t = m.seq[e.hp < e.def.hp / 2 && m.seq['damaged-turret'] ? 'damaged-turret' : 'turret']; drawFrame(name, e.owner, t[0] + facingIndex(e.tface ?? 0, t[2]), cx, cy); }
  if (e.def.income && e.built >= 1 && Math.sin(G.t * 2 + e.id) > .97) addLocalSparkle(cx, cy - 10);
  ctx.globalAlpha = 1;
  ctx.filter = 'none';
}
function addLocalSparkle(x, y) { G.fx.push({ k: 'coin', x, y, t: 0, life: .9 }); }
function drawUnit(e) {
  const d = e.def, name = e.type, m = META[name];
  if (!m) return;
  if (e.hitT > 0) e.hitT -= 1 / 60;
  const hiddenMine = e.owner === ME && (d.stealth || (d.burrow && (e.still || 0) > 2)) && !(e.revealT > 0);
  if (hiddenMine) ctx.globalAlpha = .45;
  if (e.boostT > 0 && ((G.t * 8) | 0) % 2) { ctx.fillStyle = 'rgba(255,211,77,.35)'; ctx.beginPath(); ctx.arc(e.x, e.y, 9, 0, 7); ctx.fill(); }
  if (d.kind === 'air') {
    const alt = 16 + Math.sin(G.t * 2 + e.id) * 1.5;
    ctx.fillStyle = 'rgba(0,0,0,.25)'; ctx.beginPath(); ctx.ellipse(e.x, e.y + 4, 10, 4, 0, 0, 7); ctx.fill();
    const fly = seq(name, 'fly-g4');
    if (fly) drawFrame(name, e.owner, fly[0] + ((e.anim * 14) | 0) % fly[1], e.x, e.y - alt);
    else {
      const body = seq(name, 'idle') || [0, 1, 32];
      drawFrame(name, e.owner, body[0] + facingIndex(e.face, body[2]), e.x, e.y - alt);
      const r = seq(name, 'rotor'); if (r) drawFrame(name, e.owner, r[0] + ((e.anim * 12) | 0) % r[1], e.x, e.y - alt);
    }
    ctx.globalAlpha = 1;
    return;
  }
  if (d.kind === 'inf') {
    let s = seq(name, 'stand'), f;
    if (e.shootT > 0 && seq(name, 'shoot')) { e.shootT -= 1 / 60; s = seq(name, 'shoot'); f = s[0] + facingIndex(e.face, s[2]) * s[1] + ((1 - e.shootT / .35) * s[1] | 0) % s[1]; }
    else if (e.moving && seq(name, 'run')) { s = seq(name, 'run'); f = s[0] + facingIndex(e.face, s[2]) * s[1] + ((e.anim * 10) | 0) % s[1]; }
    else f = s[0] + facingIndex(e.face, s[2]);
    ctx.fillStyle = 'rgba(0,0,0,.25)'; ctx.beginPath(); ctx.ellipse(e.x, e.y + 6, 6, 3, 0, 0, 7); ctx.fill();
    drawFrame(name, e.owner, f, e.x, e.y - 2);
    if (d.hero) { ctx.fillStyle = '#ffd34d'; ctx.font = 'bold 8px sans-serif'; ctx.fillText('★', e.x - 3, e.y - (m.fh / 2) - 2); }
  } else {
    const body = seq(name, e.moving && seq(name, 'move') ? 'move' : 'idle') || [0, 1, 32];
    let f = body[0] + facingIndex(e.face, body[2]) * body[1] + (body[1] > 1 ? ((e.anim * 8) | 0) % body[1] : 0);
    if (d.harv && e.hstate === 'harvest' && seq(name, 'harvest')) { const s = seq(name, 'harvest'); f = s[0] + facingIndex(e.face, s[2]) * s[1] + ((e.anim * 8) | 0) % s[1]; }
    const img = d.harv && META[name] ? name : name;
    drawFrame(img, e.owner, f, e.x, e.y);
    if (d.turret && seq(name, 'turret')) { const t = seq(name, 'turret'); drawFrame(name, e.owner, t[0] + facingIndex(e.tface ?? e.face, t[2]), e.x, e.y - 2); }
    if (d.harv && e.carry > 0) { ctx.fillStyle = G.players[e.owner].fac === 'dt' ? '#f1d468' : '#8a5a22'; ctx.fillRect(e.x - 5, e.y - 14, 10 * e.carry / 700, 2); }
    if (e.load && e.load.length && e.owner === ME) { ctx.fillStyle = '#fff'; ctx.font = 'bold 8px sans-serif'; ctx.fillText(e.load.length + '/' + d.cargo, e.x - 6, e.y - 16); }
  }
  ctx.globalAlpha = 1;
}
function drawSelection(e) {
  const c = e.owner === ME ? 'rgba(255,255,255,.95)' : 'rgba(255,110,110,.95)';
  ctx.strokeStyle = c; ctx.lineWidth = 1.2;
  let x0, y0, x1, y1;
  if (e.bldg) { x0 = e.cx * CELL; y0 = e.cy * CELL; x1 = x0 + e.w * CELL; y1 = y0 + e.h * CELL; }
  else { const r = radiusOf(e) + 4, up = e.def.kind === 'air' ? 16 : 3; x0 = e.x - r; x1 = e.x + r; y0 = e.y - up - r - 2; y1 = e.y - up + r; }
  const L = Math.min(7, (x1 - x0) / 3);
  ctx.beginPath();
  for (const [x, y, sx, sy] of [[x0, y0, 1, 1], [x1, y0, -1, 1], [x0, y1, 1, -1], [x1, y1, -1, -1]]) { ctx.moveTo(x + sx * L, y); ctx.lineTo(x, y); ctx.lineTo(x, y + sy * L); }
  ctx.stroke();
  drawHealth(e);
}
function drawHealth(e) {
  const w = e.bldg ? e.w * CELL - 6 : e.def.kind === 'inf' ? 16 : 24;
  const up = e.def.kind === 'air' ? 16 : 0;
  const x = e.bldg ? e.cx * CELL + 3 : e.x - w / 2, y = e.bldg ? e.cy * CELL - 4 : e.y - up - (e.def.kind === 'inf' ? 18 : 22);
  const k = clamp(e.hp / e.def.hp, 0, 1);
  ctx.fillStyle = 'rgba(0,0,0,.65)'; ctx.fillRect(x - 1, y - 1, w + 2, 4);
  ctx.fillStyle = k > .6 ? '#5fe07a' : k > .3 ? '#ffc247' : '#ff5d5d'; ctx.fillRect(x, y, w * k, 2);
  // segments, Cameo style
  ctx.fillStyle = 'rgba(0,0,0,.45)';
  const seg = e.bldg ? 8 : 4;
  for (let i = 1; i < seg; i++) ctx.fillRect(x + (w * i / seg) | 0, y, .6, 2);
  if (e.repairing) { ctx.fillStyle = '#8fd3ff'; ctx.font = 'bold 9px sans-serif'; ctx.fillText('🔧', x + w / 2 - 5, y - 3); }
}
let fogCanvas = null, fogData = null;
function drawFog() {
  // one pixel per cell, scaled up with smoothing for soft edges
  if (!fogCanvas) { fogCanvas = document.createElement('canvas'); fogCanvas.width = MW; fogCanvas.height = MH; fogData = fogCanvas.getContext('2d').createImageData(MW, MH); }
  const p = fogData.data;
  for (let i = 0; i < MW * MH; i++) { const v = G.vis[i]; p[i * 4 + 3] = v === 2 ? 0 : v === 1 ? 120 : 255; }
  fogCanvas.getContext('2d').putImageData(fogData, 0, 0);
  ctx.imageSmoothingEnabled = true;
  ctx.drawImage(fogCanvas, -CELL / 2, -CELL / 2, MW * CELL + CELL, MH * CELL + CELL);
  ctx.imageSmoothingEnabled = false;
}
function renderMini() {
  const W = MW * 2;
  if (!G.miniBg || (G.t | 0) % 3 === 0 && G.miniT !== (G.t | 0)) {
    G.miniT = G.t | 0;
    const bg = G.miniBg || (G.miniBg = mctx.createImageData(W, W));
    const p = bg.data;
    for (let y = 0; y < MH; y++) for (let x = 0; x < MW; x++) {
      const t = G.terrain[idx(x, y)], r = G.res[idx(x, y)], v = G.vis[idx(x, y)];
      let c = t === 1 ? [61, 111, 168] : t === 2 ? [40, 90, 30] : t === 3 ? [120, 115, 105] : [92, 128, 56];
      if (r) c = [220, 190, 70];
      if (v === 0) c = [0, 0, 0]; else if (v === 1) c = c.map((q) => q * .55);
      for (let k = 0; k < 4; k++) { const o = ((y * 2 + (k >> 1)) * W + x * 2 + (k & 1)) * 4; p[o] = c[0]; p[o + 1] = c[1]; p[o + 2] = c[2]; p[o + 3] = 255; }
    }
  }
  mctx.putImageData(G.miniBg, 0, 0);
  for (const e of G.ents) {
    if (e.hp <= 0 || !visibleTo0(e)) continue;
    mctx.fillStyle = `rgb(${TEAM_RGB[e.owner]})`;
    if (e.bldg) mctx.fillRect(e.cx * 2, e.cy * 2, e.w * 2, e.h * 2);
    else mctx.fillRect(e.x / CELL * 2 - 1, e.y / CELL * 2 - 1, 2, 2);
  }
  mctx.strokeStyle = '#fff'; mctx.lineWidth = 1;
  mctx.strokeRect(G.cam.x / CELL * 2, G.cam.y / CELL * 2, viewW() / G.cam.z / CELL * 2, VH / G.cam.z / CELL * 2);
}

// ---------------------------------------------------------------- sidebar
function buildSidebar() {
  const p = G.players[ME];
  const box = $('#items');
  box.innerHTML = '';
  for (const t of ORDER[p.fac][G.tab]) {
    const d = DEFS[t];
    const el = document.createElement('div');
    el.className = 'item'; el.dataset.type = t;
    const icon = META[t] || META[d.img] ? (d.img && !META[t] ? d.img : t) : t;
    el.innerHTML = `<img src="assets/icon/${icon}.png" alt=""><div class="prog"></div><div class="cost">${d.cost}</div><div class="cnt"></div>`;
    box.appendChild(el);
    // tap: build / train; hold: cancel; a ready building (or a wall) is dragged onto the map to place it
    let longDone = false, timer = 0, drag = null;
    el.addEventListener('pointerdown', (ev) => {
      ev.preventDefault(); el.setPointerCapture(ev.pointerId);
      longDone = false; drag = { x: ev.clientX, y: ev.clientY, on: false };
      timer = setTimeout(() => { if (drag && drag.on) return; longDone = true; if (act({ c: 'cancel', type: t }) !== false) { snd('peck', .5); hint('Annulé : ' + d.name); } }, 550);
    });
    el.addEventListener('pointermove', (ev) => {
      if (!drag || longDone) return;
      if (!drag.on && Math.hypot(ev.clientX - drag.x, ev.clientY - drag.y) > 10 && canDragPlace(t)) { drag.on = true; clearTimeout(timer); G.place = { type: t }; }
      if (drag.on) dragPlace(ev.clientX, ev.clientY);
    });
    el.addEventListener('pointerup', (ev) => {
      ev.preventDefault(); clearTimeout(timer);
      if (drag && drag.on) dropPlace(ev.clientX, ev.clientY);
      else if (!longDone) clickItem(t);
      drag = null;
    });
    el.addEventListener('pointercancel', () => { clearTimeout(timer); drag = null; if (G.place) endPlace(); });
    el.addEventListener('contextmenu', (ev) => ev.preventDefault());
  }
  refreshSidebar();
}
function clickItem(t) {
  const p = G.players[ME], d = DEFS[t];
  if (d.wall) { hint(has(ME, 'fact') ? d.name + ' : glisse l\'icône sur la carte pour poser chaque morceau (' + d.cost + ' pièce).' : 'Plus de bâtiment principal'); return; }
  if (d.b && p.q.bldg && p.q.bldg.type === t && p.q.bldg.ready && !p.q.bwait.length) { hint(d.name + ' est prêt : glisse son icône sur la carte, près de ta base.'); return; }
  if (NET && NET.role === 'guest') {
    // the host decides; show the obvious refusals right away
    if (!reqMet(ME, t)) { hint('Il faut d\'abord : ' + reqName(p, d.req)); return; }
    if (d.b && p.q.bldg && p.q.bwait.length >= 5) { hint('File d\'attente pleine'); return; }
    act({ c: 'build', type: t }); hint(d.b && p.q.bldg ? d.name + ' ajouté à la file d\'attente' : d.name + (d.desc ? ' — ' + d.desc : '')); snd('chksel1', .4); return;
  }
  const r = act({ c: 'build', type: t });
  if (r === 'place') { hint(d.name + ' est prêt : glisse son icône sur la carte, près de ta base.'); return; }
  if (r === 'queued') { hint(d.name + ' ajouté à la file d\'attente (il démarre quand le bâtiment en cours est posé)'); snd('chksel1', .4); return; }
  if (r) { hint(r); snd('peck', .3); return; }
  hint(d.name + (d.desc ? ' — ' + d.desc : ''));
  snd('chksel1', .4);
}
function refreshSidebar() {
  const p = G.players[ME];
  for (const el of document.querySelectorAll('#items .item')) {
    const t = el.dataset.type, d = DEFS[t];
    const locked = !!(!reqMet(ME, t) || (d.b ? !has(ME, 'fact') : !producerFor(ME, t)) || (d.max && G.ents.filter((e) => e.owner === ME && e.type === t && e.hp > 0).length >= d.max));
    el.classList.toggle('locked', locked);
    el.classList.toggle('poor', p.money < d.cost * .1);
    let prog = 0, cnt = '', ready = false;
    if (d.b) {
      const n = (p.q.bldg && p.q.bldg.type === t ? 1 : 0) + p.q.bwait.filter((x) => x === t).length;
      if (n > 1) cnt = n;
      if (p.q.bldg && p.q.bldg.type === t) { prog = p.q.bldg.prog; ready = p.q.bldg.ready; }
      else if (n) cnt = n;
    }
    else { const q = p.q[d.from]; const mine = q.filter((i) => i.type === t); if (mine.length) { cnt = mine.length > 1 ? mine.length : ''; if (q[0].type === t) prog = q[0].prog; } }
    el.querySelector('.prog').style.setProperty('--p', (prog * 100).toFixed(1) + '%');
    el.querySelector('.prog').style.display = prog > 0 && prog < 1 ? '' : 'none';
    el.querySelector('.cnt').textContent = cnt;
    let r = el.querySelector('.ready');
    if (ready && !r) { r = document.createElement('div'); r.className = 'ready'; r.textContent = 'PRÊT'; el.appendChild(r); }
    if (!ready && r) r.remove();
  }
  $('#money').textContent = Math.floor(p.money).toLocaleString('fr-FR');
  // tab badges: things in production / a building ready to place
  for (const b of document.querySelectorAll('#tabs button')) {
    const list = ORDER[p.fac][b.dataset.tab] || [];
    let n = 0, ready = false;
    for (const t of list) { const d = DEFS[t]; if (d.b) { if (p.q.bldg && p.q.bldg.type === t) { n++; ready = ready || p.q.bldg.ready; } n += p.q.bwait.filter((x) => x === t).length; } else n += (p.q[d.from] || []).filter((i) => i.type === t).length; }
    const i = b.querySelector('i');
    i.className = ready ? 'ready' : n ? 'n' : ''; i.textContent = ready ? '✓' : n || '';
  }
  updateSelbar();
  // deploy button and special powers
  const dep = G.sel.some((e) => e.owner === ME && e.unit && (e.def.mcv || (e.def.cargo && (e.load && e.load.length || e.loaded))));
  $('#btn-deploy').classList.toggle('hidden', !dep);
  const pw = [];
  if (p.superMax) pw.push(['super', p.superName, p.superT / p.superMax]);
  if (p.radarMax) pw.push(['radar', p.radarName, p.radarT / p.radarMax]);
  const box = $('#powers');
  const key = pw.map((x) => x[0] + x[1]).join();
  if (box.dataset.key !== key) { box.dataset.key = key; box.innerHTML = pw.map((x) => `<button data-p="${x[0]}"><span class="pfill"></span><span class="ptxt">${x[1]}</span></button>`).join(''); }
  pw.forEach(([k, , r]) => { const b = box.querySelector(`[data-p="${k}"]`); if (!b) return; b.querySelector('.pfill').style.width = Math.min(100, r * 100) + '%'; b.classList.toggle('ready', r >= 1); b.classList.toggle('on', G.target === k); });
  const pe = $('#power'), scale = Math.max(p.power, p.powerUse, 1) * 1.15;
  $('#pw-fill').style.width = (p.power / scale * 100) + '%';
  $('#pw-use').style.left = (p.powerUse / scale * 100) + '%';
  $('#pw-txt').textContent = `⚡ ${p.powerUse}/${p.power}`;
  pe.classList.toggle('low', lowPower(p));
  const tt = Math.floor(G.t);
  $('#clock').textContent = `${String(Math.floor(tt / 60)).padStart(2, '0')}:${String(tt % 60).padStart(2, '0')}`;
}
let hintTimer = 0;
function hint(s) { $('#hint').textContent = s; clearTimeout(hintTimer); hintTimer = setTimeout(() => ($('#hint').textContent = ''), 6000); }
const TAB_NAMES = { base: 'Bâtiments', def: 'Défenses', inf: 'Fantassins', veh: 'Véhicules', air: 'Aviation' };
function buzz(ms = 8) { try { navigator.vibrate && navigator.vibrate(ms); } catch (e) {} }
// ---- selection bar: who is selected, and what can be done with them
let selKey = '';
function updateSelbar() {
  const bar = $('#selbar');
  const sel = G.sel.filter((e) => e.hp > 0);
  if (!sel.length) { bar.classList.add('hidden'); selKey = ''; return; }
  bar.classList.remove('hidden');
  const mine = sel.filter((e) => e.owner === ME);
  const units = mine.filter((e) => e.unit), bld = mine.find((e) => e.bldg);
  const groups = new Map();
  for (const e of sel) { const g = groups.get(e.type) || groups.set(e.type, []).get(e.type); g.push(e); }
  const key = [...groups.entries()].map(([t, l]) => t + l.length).join() + (bld ? 'b' + bld.id : '');
  if (key !== selKey) {
    selKey = key;
    const icons = [...groups.entries()].slice(0, 5).map(([t, l]) => `<div class="sel-ic" data-t="${t}"><img src="assets/icon/${t}.png" alt=""><b>${l.length > 1 ? l.length : ''}</b><i></i></div>`).join('');
    const one = sel.length === 1 ? sel[0] : null;
    const name = one ? `<div class="sel-name"><strong>${one.def.name}</strong>${one.owner === ME ? '' : 'ennemi'}</div>` : `<div class="sel-name"><strong>${sel.length} unités</strong></div>`;
    $('#sel-icons').innerHTML = icons + name;
  }
  for (const el of document.querySelectorAll('.sel-ic')) {
    const l = groups.get(el.dataset.t) || [];
    const k = l.reduce((a, e) => a + clamp(e.hp / e.def.hp, 0, 1), 0) / Math.max(1, l.length);
    el.style.setProperty('--hp', (k * 100) + '%'); el.style.setProperty('--hpc', k > .6 ? 'var(--ok)' : k > .3 ? 'var(--warn)' : 'var(--bad)');
  }
  const fighters = units.some((e) => !e.def.harv);
  $('#btn-amove').classList.toggle('hidden', !fighters);
  $('#btn-stop').classList.toggle('hidden', !units.length);
  $('#btn-repair').classList.toggle('hidden', !bld);
  $('#btn-sell').classList.toggle('hidden', !bld || bld.def.b === 'fact' && G.ents.filter((e) => e.owner === ME && e.def.b === 'fact').length < 2);
  if (bld) $('#btn-repair').classList.toggle('on', !!bld.repairing);
}
let toastTimer = 0;
function toast(s, bad) { const t = $('#toast'); t.textContent = s; t.classList.toggle('bad', !!bad); t.classList.add('show'); clearTimeout(toastTimer); toastTimer = setTimeout(() => t.classList.remove('show'), 2800); }
function canDragPlace(t) {
  const d = DEFS[t], p = G.players[ME];
  if (d.wall) return has(ME, 'fact');
  return !!(d.b && p.q.bldg && p.q.bldg.type === t && p.q.bldg.ready);
}
// the building follows the finger, a little above it so the finger does not hide it
function dragPlace(sx, sy) {
  const d = DEFS[G.place.type], [wx, wy] = toWorld(sx, sy - 40);
  G.place.cx = Math.round(wx / CELL - d.w / 2); G.place.cy = Math.round(wy / CELL - d.h / 2);
  G.place.sx = sx; G.place.sy = sy;
  // drag near the edge of the map view: the view scrolls
  // the view scrolls at the edges only once the finger has come well inside the map, so leaving the sidebar does not move it
  const m = 36, sp = 9 / G.cam.z;
  if (sx > 70 && sx < viewW() - 70 && sy > 70 && sy < VH - 70) G.place.armed = true;
  if (G.place.armed) {
    if (sx < m) G.cam.x -= sp; else if (sx > viewW() - m && sx < viewW()) G.cam.x += sp;
    if (sy < m) G.cam.y -= sp; else if (sy > VH - m) G.cam.y += sp;
    clampCam();
  }
}
function dropPlace(sx, sy) {
  const pl = G.place;
  G.place = null;
  if (!pl || pl.cx === undefined) return;
  if (sx >= viewW()) { hint('Placement annulé'); return; }
  const p = G.players[ME], d = DEFS[pl.type];
  if (!canPlace(p, pl.type, pl.cx, pl.cy)) { hint('Impossible ici : il faut un terrain libre et dégagé, près de ta base. Réessaie.'); snd('peck', .3); return; }
  if (d.wall) {
    if (p.money < d.cost) { hint('Pas assez d\'argent'); return; }
    act({ c: 'wall', type: pl.type, cx: pl.cx, cy: pl.cy }); snd('peck', .5);
    return;
  }
  act({ c: 'place', cx: pl.cx, cy: pl.cy });
  snd('catapult', .6);
  hint('');
}
function beginPlace(t) {
  G.place = { type: t };
  const f = G.ents.find((e) => e.bldg && e.owner === ME && e.def.b === 'fact') || G.ents.find((e) => e.bldg && e.owner === ME);
  if (f) {
    // suggest a free spot near the base
    const d = DEFS[t];
    outer: for (const strict of [true, false]) for (let r = 1; r < 10; r++) for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) {
      if (canPlace(G.players[ME], t, f.cx + dx, f.cy + dy) && (!strict || d.w === 1 || ringFree(f.cx + dx, f.cy + dy, d.w, d.h))) { G.place.cx = f.cx + dx; G.place.cy = f.cy + dy; break outer; }
    }
    if (G.place.cx === undefined) { G.place.cx = f.cx; G.place.cy = f.cy + f.h + 1; }
    centerOn((G.place.cx + d.w / 2) * CELL, (G.place.cy + d.h / 2) * CELL);
  }
  $('#placebar').classList.remove('hidden');
}
function endPlace() { G.place = null; $('#placebar').classList.add('hidden'); }

// ---------------------------------------------------------------- input (touch, pen and mouse through pointer events)
const LONG = 380;
const input = { ptrs: new Map(), mode: null, box: null, longT: 0, sx: 0, sy: 0, lastTap: 0 };
canvas.addEventListener('pointerdown', (ev) => {
  if (!G || G.paused || G.demo) return;
  G.fling = null;
  canvas.setPointerCapture(ev.pointerId);
  input.ptrs.set(ev.pointerId, { x: ev.clientX, y: ev.clientY });
  if (input.ptrs.size === 1) {
    input.mode = 'maybe'; input.sx = ev.clientX; input.sy = ev.clientY; input.camX = G.cam.x; input.camY = G.cam.y;
    input.longT = performance.now(); input.box = null;
    if (ev.pointerType === 'mouse' && ev.button === 2) { input.mode = 'right'; input.longT = 0; }
  } else if (input.ptrs.size === 2) {
    const [a, b] = [...input.ptrs.values()];
    input.mode = 'pinch'; input.longT = 0; input.box = null;
    input.pd = dist(a.x, a.y, b.x, b.y); input.pz = G.cam.z;
    input.pm = toWorld((a.x + b.x) / 2, (a.y + b.y) / 2);
  }
});
canvas.addEventListener('pointermove', (ev) => {
  if (!input.ptrs.has(ev.pointerId)) return;
  input.ptrs.set(ev.pointerId, { x: ev.clientX, y: ev.clientY });
  if (input.mode === 'pinch' && input.ptrs.size >= 2) {
    const [a, b] = [...input.ptrs.values()];
    G.cam.z = clamp(input.pz * dist(a.x, a.y, b.x, b.y) / input.pd, .7, 3.5);
    const mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2;
    G.cam.x = input.pm[0] - mx / G.cam.z; G.cam.y = input.pm[1] - my / G.cam.z; clampCam();
    return;
  }
  const dx = ev.clientX - input.sx, dy = ev.clientY - input.sy;
  if (input.mode === 'maybe') {
    if (Math.hypot(dx, dy) > 10) {
      if (input.longT && performance.now() - input.longT >= LONG) input.mode = 'box';
      else if (G.place) input.mode = 'placedrag';
      else input.mode = 'pan';
      input.longT = 0;
    }
  }
  if (input.mode === 'pan') {
    const nx = input.camX - dx / G.cam.z, ny = input.camY - dy / G.cam.z, now = performance.now(), el = Math.max(1, now - (input.lastMoveT || now - 16));
    G.camV = { x: (nx - G.cam.x) / el * 1000, y: (ny - G.cam.y) / el * 1000 }; input.lastMoveT = now;
    G.cam.x = nx; G.cam.y = ny; clampCam();
  }
  if (input.mode === 'box') input.box = { x0: input.sx, y0: input.sy, x1: ev.clientX, y1: ev.clientY };
  if (input.mode === 'placedrag') movePlace(ev.clientX, ev.clientY);
});
function endPointer(ev) {
  if (!input.ptrs.has(ev.pointerId)) return;
  input.ptrs.delete(ev.pointerId);
  if (input.mode === 'pinch') { if (!input.ptrs.size) input.mode = null; return; }
  if (input.ptrs.size) return;
  const m = input.mode;
  input.mode = null;
  if (m === 'pan' && G.camV && performance.now() - (input.lastMoveT || 0) < 60) G.fling = { x: G.camV.x, y: G.camV.y }; else G.fling = null;
  const held = input.longT && performance.now() - input.longT >= LONG;
  input.longT = 0;
  if (m === 'box' && input.box) { boxSelect(input.box); input.box = null; return; }
  if (m === 'right') { command(ev.clientX, ev.clientY, true); return; }
  if (m === 'maybe' && ev.type === 'pointerup') {
    if (held && !G.place) { selectSameType(ev.clientX, ev.clientY); return; }
    tap(ev.clientX, ev.clientY);
  }
}
canvas.addEventListener('pointerup', endPointer);
canvas.addEventListener('pointercancel', endPointer);
canvas.addEventListener('contextmenu', (ev) => ev.preventDefault());
canvas.addEventListener('wheel', (ev) => {
  if (!G) return;
  ev.preventDefault();
  const w = toWorld(ev.clientX, ev.clientY);
  G.cam.z = clamp(G.cam.z * (ev.deltaY < 0 ? 1.1 : .9), .7, 3.5);
  G.cam.x = w[0] - ev.clientX / G.cam.z; G.cam.y = w[1] - ev.clientY / G.cam.z; clampCam();
}, { passive: false });

function movePlace(sx, sy) {
  const d = DEFS[G.place.type], [wx, wy] = toWorld(sx, sy);
  G.place.cx = Math.round(wx / CELL - d.w / 2); G.place.cy = Math.round(wy / CELL - d.h / 2);
}
function entityAt(wx, wy, filter) {
  let best = null, bd = 1e9;
  for (const e of G.ents) {
    if (e.hp <= 0 || !visibleTo0(e) || (filter && !filter(e))) continue;
    if (e.bldg) { if (wx >= e.cx * CELL && wx < (e.cx + e.w) * CELL && wy >= e.cy * CELL - 8 && wy < (e.cy + e.h) * CELL) { const d = 30; if (d < bd) { bd = d; best = e; } } continue; }
    const d = dist(wx, wy, e.x, e.y - (e.def.kind === 'air' ? 16 : 3));
    const r = (e.def.kind === 'inf' ? 13 : 17) / Math.min(1, G.cam.z / 1.5);
    if (d < r && d < bd) { bd = d; best = e; }
  }
  return best;
}
function tap(sx, sy) {
  const [wx, wy] = toWorld(sx, sy);
  if (G.place) { movePlace(sx, sy); return; }
  const now = performance.now(), dbl = now - input.lastTap < 300 && dist(sx, sy, input.lastX, input.lastY) < 30;
  input.lastTap = now; input.lastX = sx; input.lastY = sy;
  if (G.target) { act({ c: 'power', kind: G.target, x: wx | 0, y: wy | 0 }); G.target = null; hint(''); return; }
  const hit = entityAt(wx, wy);
  const mySel = G.sel.filter((e) => e.owner === ME && e.unit);
  // own transport tapped with infantry selected: they climb in; own building tapped with an engineer: repair
  if (hit && hit.owner === ME && mySel.length && !mySel.includes(hit)) {
    if (hit.def.cargo && mySel.some((u) => u.def.kind === 'inf')) { act({ c: 'enter', tid: hit.id, ids: mySel.filter((u) => u.def.kind === 'inf').map((u) => u.id) }); voice(mySel[0], 'ack'); hint('Les fantassins montent à bord'); return; }
    if (hit.bldg && hit.hp < hit.def.hp && mySel.some((u) => u.def.eng)) { act({ c: 'go', tid: hit.id, ids: mySel.filter((u) => u.def.eng).map((u) => u.id), x: hit.x | 0, y: hit.y | 0 }); voice(mySel[0], 'ack'); hint('Réparation en route'); return; }
  }
  if (hit && hit.owner === ME) {
    if (dbl && hit.unit) { selectSameType(sx, sy); return; }
    if (hit.unit) { G.sel = [hit]; voice(hit, 'sel'); }
    else {
      G.sel = [hit];
      hint(hit.def.name + ` — ${Math.ceil(hit.hp)} / ${hit.def.hp}`);
    }
    G.amove = false; updateActionButtons();
    return;
  }
  if (mySel.length) { command(sx, sy, false); return; }
  if (hit) { G.sel = [hit]; hint(hit.def.name + ' (ennemi)'); return; }
  G.sel = [];
}
function command(sx, sy, forceMove) {
  const [wx, wy] = toWorld(sx, sy);
  const units = G.sel.filter((e) => e.owner === ME && e.unit && e.hp > 0);
  if (!units.length) {
    // a production building is selected: tapping the ground sets where new units gather
    const b = G.sel.find((e) => e.owner === ME && e.bldg && (e.def.b === 'barr' || e.def.b === 'weap'));
    if (b) { act({ c: 'rally', x: cellOf(wx), y: cellOf(wy) }); G.fx.push({ k: 'mark', x: wx, y: wy, t: 0, life: .5, c: '#8cf' }); hint('Point de ralliement placé'); }
    return;
  }
  const hit = entityAt(wx, wy, (e) => e.owner !== ME);
  const attack = hit && !forceMove && units.some((u) => !u.def.harv && canTarget(u, hit) || u.def.eng && hit.bldg);
  act({ c: 'go', ids: units.map((u) => u.id), x: wx | 0, y: wy | 0, amove: !!G.amove, tid: attack ? hit.id : 0 });
  G.fx.push(attack ? { k: 'mark', x: hit.x, y: hit.y, t: 0, life: .5, c: '#f55' } : { k: 'mark', x: wx, y: wy, t: 0, life: .5, c: G.amove ? '#f95' : '#9f9' });
  voice(units[0], 'ack');
  if (G.amove) { G.amove = false; updateActionButtons(); }
}
// every player action goes through here: applied directly, or sent to the host in multiplayer
function act(cmd) {
  if (NET && NET.role === 'guest') { netSend({ k: 'cmd', cmd }); return null; }
  return doCmd(ME, cmd);
}
function doCmd(owner, c) {
  const p = G.players[owner];
  if (!p || G.over) return null;
  switch (c.c) {
    case 'go': {
      const units = (c.ids || []).map((id) => G.byId.get(id)).filter((e) => e && e.owner === owner && e.unit && e.hp > 0);
      const fighters = units.filter((u) => !u.def.harv), harv = units.filter((u) => u.def.harv);
      const target = c.tid && G.byId.get(c.tid);
      const engs = units.filter((u) => u.def.eng);
      if (target && target.bldg && engs.length) for (const u of engs) { u.order = { t: 'eng', id: target.id }; u.path = null; }
      if (target && target.owner !== owner && target.hp > 0 && fighters.some((u) => canTarget(u, target))) { orderAttack(fighters, target); return null; }
      if (target && target.bldg && engs.length) return null;
      // harvesters sent onto a resource cell harvest there
      const cx = cellOf(c.x), cy = cellOf(c.y);
      if (harv.length && G.res[idx(cx, cy)] > 0) { for (const h of harv) { h.rc = [cx, cy]; h.hstate = 'goto'; h.order = { t: 'harvest' }; h.path = findPath(cellOf(h.x), cellOf(h.y), cx, cy); } }
      else if (harv.length) orderMove(harv, c.x, c.y, false);
      orderMove(fighters, c.x, c.y, !!c.amove);
      return null;
    }
    case 'enter': {
      const t = G.byId.get(c.tid);
      if (!t || t.owner !== owner || !t.def.cargo) return null;
      for (const id of c.ids || []) { const u = G.byId.get(id); if (u && u.owner === owner && u.unit && u.def.kind === 'inf' && !u.def.hero) { u.order = { t: 'enter', id: t.id }; u.path = null; } }
      return null;
    }
    case 'deploy': {
      for (const id of c.ids || []) {
        const u = G.byId.get(id);
        if (!u || u.owner !== owner || u.hp <= 0) continue;
        if (u.def.mcv && !deployMcv(u)) notify(owner, 'Impossible de se déployer ici : il faut un terrain libre de 3 × 3 cases');
        if (u.def.cargo) unload(u);
      }
      return null;
    }
    case 'wall': {
      const d = DEFS[c.type];
      if (!d || !d.wall || d.fac !== p.fac || p.money < d.cost || !canPlace(p, c.type, c.cx | 0, c.cy | 0)) return false;
      p.money -= d.cost;
      const w = spawnBuilding(c.type, owner, c.cx | 0, c.cy | 0); w.built = .5;
      return true;
    }
    case 'power': usePower(p, c.kind, c.x | 0, c.y | 0); return null;
    case 'stop': for (const id of c.ids || []) { const u = G.byId.get(id); if (u && u.owner === owner && u.unit && !u.def.harv) { u.order = { t: 'idle' }; u.path = null; u.target = null; u.prevOrder = null; } } return null;
    case 'sell': {
      const b = G.byId.get(c.id);
      if (!b || !b.bldg || b.owner !== owner || b.hp <= 0) return null;
      p.money += Math.floor((b.def.cost || 0) * .5 * b.hp / b.def.hp);
      // a few soldiers walk out, as in Cameo
      const inf = ORDER[p.fac].inf[1];
      for (let k = 0; k < Math.min(3, Math.floor(b.w * b.h / 3)); k++) { const cl = nearestFree(b.cx + (b.w >> 1), b.cy + b.h, 4); if (cl) spawnUnit(inf, owner, cl[0] * CELL + 12, cl[1] * CELL + 12); }
      b.vanish = true; b.hp = 0;
      for (let k = 0; k < b.w * b.h; k++) addFx({ k: 'boom', x: b.cx * CELL + Math.random() * b.w * CELL, y: b.cy * CELL + Math.random() * b.h * CELL, t: -Math.random() * .4, life: .6, r: 10, dust: true });
      return null;
    }
    case 'repair': { const b = G.byId.get(c.id); if (b && b.bldg && b.owner === owner) b.repairing = !b.repairing; return null; }
    case 'rally': p.rally = [clamp(c.x | 0, 0, MW - 1), clamp(c.y | 0, 0, MH - 1)]; return null;
    case 'build': { if (!DEFS[c.type] || DEFS[c.type].fac !== p.fac) return null; const r = startBuild(p, c.type); if (r && r !== 'place' && r !== 'queued' && owner !== ME) notify(owner, r); return r; }
    case 'cancel': return cancelBuild(p, c.type);
    case 'place': { const ok = placeBuilding(p, c.cx | 0, c.cy | 0); if (!ok && owner !== ME) notify(owner, 'Impossible de poser le bâtiment ici'); return ok; }
  }
  return null;
}
function boxSelect(b) {
  const [ax, ay] = toWorld(Math.min(b.x0, b.x1), Math.min(b.y0, b.y1)), [bx, by] = toWorld(Math.max(b.x0, b.x1), Math.max(b.y0, b.y1));
  const s = G.ents.filter((e) => e.unit && e.owner === ME && e.hp > 0 && e.x >= ax && e.x <= bx && e.y >= ay && e.y <= by);
  const fighters = s.filter((e) => !e.def.harv);
  G.sel = fighters.length ? fighters : s;
  if (G.sel.length) voice(G.sel[0], 'sel');
}
function selectSameType(sx, sy) {
  const [wx, wy] = toWorld(sx, sy);
  const hit = entityAt(wx, wy, (e) => e.owner === ME && e.unit);
  if (!hit) return;
  G.sel = G.ents.filter((e) => e.unit && e.owner === ME && e.hp > 0 && e.type === hit.type && onScreen(e.x, e.y, 0));
  voice(hit, 'sel');
}
function updateActionButtons() { $('#btn-amove').classList.toggle('on', G.amove); }

// ---------------------------------------------------------------- buttons & screens
let chosenFac = 'dt', chosenDiff = 1;
document.querySelectorAll('.pick').forEach((b) => b.addEventListener('click', () => { chosenFac = b.dataset.fac; document.querySelectorAll('.pick').forEach((o) => o.classList.toggle('on', o === b)); }));
document.querySelectorAll('.diff').forEach((b) => b.addEventListener('click', () => { chosenDiff = +b.dataset.d; document.querySelectorAll('.diff').forEach((o) => o.classList.toggle('on', o === b)); }));
document.querySelectorAll('#tabs button').forEach((b) => b.addEventListener('click', () => { G.tab = b.dataset.tab; document.querySelectorAll('#tabs button').forEach((o) => o.classList.toggle('on', o === b)); $('#tab-name').textContent = TAB_NAMES[G.tab]; buildSidebar(); buzz(5); }));
$('#btn-play').addEventListener('click', () => { start(); });
$('#btn-help').addEventListener('click', () => $('#help').classList.remove('hidden'));
$('#btn-multi').addEventListener('click', () => { $('#mp').classList.remove('hidden'); lobby('', false); });
$('#btn-host').addEventListener('click', () => hostGame());
$('#btn-join').addEventListener('click', () => joinGame());
$('#mp-input').addEventListener('keydown', (ev) => { if (ev.key === 'Enter') joinGame(); });
$('#btn-mp-back').addEventListener('click', () => { closeNet(); $('#mp').classList.add('hidden'); });
$('#btn-help-close').addEventListener('click', () => $('#help').classList.add('hidden'));
// control groups: tap selects, hold saves the current selection, second tap centres the view
(() => {
  for (const b of document.querySelectorAll('.grp[data-g]')) {
    let t = 0, held = false, last = 0;
    b.addEventListener('pointerdown', () => { held = false; t = setTimeout(() => { held = true; const ids = G.sel.filter((e) => e.owner === ME && e.unit).map((e) => e.id); G.groups = G.groups || {}; G.groups[b.dataset.g] = ids; b.classList.toggle('set', ids.length > 0); hint(ids.length ? `Groupe ${b.dataset.g} enregistré (${ids.length})` : `Groupe ${b.dataset.g} vidé`); buzz(30); }, 500); });
    b.addEventListener('pointerup', () => {
      clearTimeout(t);
      if (held || !G) return;
      const ids = (G.groups || {})[b.dataset.g] || [];
      const units = ids.map((id) => G.byId.get(id)).filter((e) => e && e.hp > 0);
      if (!units.length) { hint(`Groupe ${b.dataset.g} vide : choisis des unités puis garde le doigt sur ${b.dataset.g}`); return; }
      const now = performance.now();
      if (now - last < 350) { const x = units.reduce((a, e) => a + e.x, 0) / units.length, y = units.reduce((a, e) => a + e.y, 0) / units.length; centerOn(x, y); }
      last = now;
      G.sel = units; voice(units[0], 'sel'); buzz();
    });
    b.addEventListener('pointerleave', () => clearTimeout(t));
  }
})();
$('#btn-stop').addEventListener('click', () => { const ids = G.sel.filter((e) => e.owner === ME && e.unit).map((e) => e.id); if (ids.length) { act({ c: 'stop', ids }); buzz(); } });
$('#btn-sell').addEventListener('click', () => { const b = G.sel.find((e) => e.owner === ME && e.bldg); if (b) { act({ c: 'sell', id: b.id }); G.sel = []; snd('crackers', .5); buzz(20); } });
$('#btn-repair').addEventListener('click', () => { const b = G.sel.find((e) => e.owner === ME && e.bldg); if (b) { act({ c: 'repair', id: b.id }); b.repairing = !b.repairing; buzz(); } });
$('#btn-all').addEventListener('click', () => { G.sel = G.ents.filter((e) => e.unit && e.owner === ME && e.hp > 0 && !e.def.harv); if (G.sel[0]) voice(G.sel[0], 'sel'); else hint('Aucune unité de combat'); });
$('#btn-amove').addEventListener('click', () => { if (!G.sel.some((e) => e.owner === ME && e.unit)) { hint('Choisis d\'abord des unités'); return; } G.amove = !G.amove; updateActionButtons(); if (G.amove) hint('Touche la destination : elles attaqueront tout sur leur chemin'); });
$('#btn-base').addEventListener('click', () => { const f = G.ents.find((e) => e.bldg && e.owner === ME && e.def.b === 'fact') || G.ents.find((e) => e.owner === ME); if (f) centerOn(f.x, f.y); });
$('#btn-deploy').addEventListener('click', () => { const ids = G.sel.filter((e) => e.owner === ME && e.unit && (e.def.mcv || e.def.cargo)).map((e) => e.id); if (ids.length) { act({ c: 'deploy', ids }); snd('catapult', .5); } });
$('#powers').addEventListener('click', (ev) => {
  const b = ev.target.closest('button'); if (!b || !G) return;
  if (!b.classList.contains('ready')) { hint('Pas encore prêt : la jauge se remplit'); return; }
  G.target = G.target === b.dataset.p ? null : b.dataset.p;
  hint(G.target ? 'Touche la carte à l\'endroit visé' : '');
});
$('#btn-desel').addEventListener('click', () => { G.sel = []; G.amove = false; updateActionButtons(); });
$('#btn-menu').addEventListener('click', () => { G.paused = true; $('#pause h2').textContent = NET ? 'Menu (la partie continue)' : 'Pause'; $('#pause').classList.remove('hidden'); });
$('#btn-resume').addEventListener('click', () => { G.paused = false; $('#pause').classList.add('hidden'); });
$('#btn-sound').addEventListener('click', () => { soundOn = !soundOn; $('#btn-sound').textContent = 'Son : ' + (soundOn ? 'oui' : 'non'); });
$('#btn-quit').addEventListener('click', () => toTitle());
$('#btn-again').addEventListener('click', () => toTitle());
$('#btn-place-ok').addEventListener('click', () => {
  const p = G.players[ME];
  if (!G.place || G.place.cx === undefined) return;
  if (!canPlace(p, G.place.type, G.place.cx, G.place.cy)) { hint('Impossible ici : choisis un terrain libre et dégagé, près de ta base'); return; }
  if (DEFS[G.place.type].wall) {
    if (p.money < DEFS[G.place.type].cost) { hint('Pas assez d\'argent'); return; }
    act({ c: 'wall', type: G.place.type, cx: G.place.cx, cy: G.place.cy });
    snd('peck', .5);
    G.place.cx++;  // next piece right beside it; tap the map to move it
    return;
  }
  act({ c: 'place', cx: G.place.cx, cy: G.place.cy });
  if (NET && NET.role === 'guest') snd('catapult', .6);
  endPlace();
});
$('#btn-place-cancel').addEventListener('click', () => endPlace());
mini.addEventListener('pointerdown', (ev) => { if (!G) return; ev.preventDefault(); miniJump(ev); mini.setPointerCapture(ev.pointerId); });
mini.addEventListener('pointermove', (ev) => { if (ev.buttons || ev.pointerType === 'touch') miniJump(ev); });
function miniJump(ev) { const r = mini.getBoundingClientRect(); centerOn((ev.clientX - r.left) / r.width * MW * CELL, (ev.clientY - r.top) / r.height * MH * CELL); }

// ---- a computer-vs-computer battle plays behind the title screen
function startDemo() {
  ME = 0;
  resize();
  newGame(Math.random() < .5 ? 'dt' : 'rd', 2);
  G.demo = true;
  G.players[0].ai = true;
  G.players[0].money = G.players[1].money = 9000;
  G.cam.z = baseZoom() * 1.15;
  G.demoT = 0;
  // fast-forward so the bases are already standing
  for (let i = 0; i < 30 * 150; i++) update(STEP);
  G.vis.fill(2);
  demoFocus(true);
}
function demoFocus(snap) {
  const fights = G.ents.filter((e) => e.unit && e.hp > 0 && e.order.t === 'attack');
  const t = fights.length ? pick(fights) : pick(G.ents.filter((e) => e.hp > 0));
  if (!t) return;
  G.demoTarget = { x: t.x, y: t.y };
  if (snap) centerOn(t.x, t.y);
}
function demoStep(dt) {
  G.vis.fill(2);
  G.demoT += dt;
  if (G.demoT > 7) { G.demoT = 0; demoFocus(); }
  if (G.over || G.t > 1500) { startDemo(); return; }
  const tg = G.demoTarget;
  if (tg) {
    const cx = G.cam.x + viewW() / 2 / G.cam.z, cy = G.cam.y + VH / 2 / G.cam.z, k = 1 - Math.exp(-dt * .8);
    centerOn(cx + (tg.x - cx) * k, cy + (tg.y - cy) * k);
  }
}
function toTitle() {
  closeNet();
  for (const sid of ['#pause', '#end', '#hud', '#mp', '#help']) $(sid).classList.add('hidden');
  $('#title').classList.remove('hidden');
  startDemo();
}
function startGame(fac, diff, guestFac) {
  $('#title').classList.add('hidden');
  $('#hud').classList.remove('hidden');
  resize();
  newGame(fac, diff, guestFac);
}
function start() {
  closeNet(); ME = 0;
  $('#title').classList.add('hidden');
  $('#hud').classList.remove('hidden');
  startGame(chosenFac, chosenDiff);
  toast(`Tu joues ${FAC_NAME[chosenFac]}. Construis un ${DEFS[chosenFac + '_powr'].name.toLowerCase()} pour commencer !`);
  try { document.documentElement.requestFullscreen && document.documentElement.requestFullscreen().catch(() => {}); } catch (e) {}
}
window.addEventListener('resize', () => { resize(); applySide(); });
document.addEventListener('visibilitychange', () => { if (document.hidden && G && !G.over && !NET) { G.paused = true; $('#pause').classList.remove('hidden'); } });


// ---------------------------------------------------------------- multiplayer
// Two phones play over the internet: the host runs the whole game and sends what happens about
// eight times a second; the guest shows it and sends its orders back. Players find each other with
// a short code through the free PeerJS service, then talk directly (WebRTC).
const TYPES = Object.keys(DEFS), TYPE_IDX = Object.fromEntries(TYPES.map((t, i) => [t, i]));
const PEER_PREFIX = 'coqconquer-mobile-';
let peerLib = null;
function loadPeer() {
  if (peerLib) return peerLib;
  peerLib = new Promise((ok, ko) => {
    if (window.Peer) return ok();
    const sc = document.createElement('script');
    sc.src = 'https://cdn.jsdelivr.net/npm/peerjs@1.5.4/dist/peerjs.min.js';
    sc.onload = () => ok(); sc.onerror = () => { peerLib = null; ko(new Error('net')); };
    document.head.appendChild(sc);
  });
  return peerLib;
}
function netSend(m) { if (NET && NET.conn && NET.conn.open) NET.conn.send(m); }
function lobby(text, showCode) {
  $('#mp-status').textContent = text;
  $('#mp-code').classList.toggle('hidden', !showCode);
}
function closeNet() {
  if (NET) { try { NET.conn && NET.conn.close(); } catch (e) {} try { NET.peer && NET.peer.destroy(); } catch (e) {} }
  NET = null;
}
async function hostGame() {
  closeNet();
  $('#mp').classList.remove('hidden');
  lobby('Connexion au service de rencontre…', false);
  try { await loadPeer(); } catch (e) { lobby('Pas de connexion Internet : le multijoueur a besoin d\'Internet.', false); return; }
  const code = Array.from({ length: 4 }, () => 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'[(Math.random() * 32) | 0]).join('');
  const peer = new Peer(PEER_PREFIX + code, { debug: 0 });
  NET = { role: 'host', peer, code };
  peer.on('open', () => { $('#mp-code').textContent = code; lobby('Donne ce code à ton ami. Il choisit « Rejoindre » et le tape. La partie démarre quand il arrive.', true); });
  peer.on('error', (err) => { lobby('Erreur de connexion (' + (err.type || err) + '). Réessaie.', false); });
  peer.on('connection', (conn) => {
    if (NET.conn) { conn.close(); return; }
    NET.conn = conn;
    conn.on('data', (m) => onHostData(m));
    conn.on('close', () => onPeerGone());
  });
}
function onHostData(m) {
  if (m.k === 'hello') {
    // the guest has arrived: create the game and send it the map
    $('#mp').classList.add('hidden');
    ME = 0;
    startGame(chosenFac, 1, m.fac);
    netSend({ k: 'init', terrain: Array.from(G.terrain), res: Array.from(G.res), players: G.players.map((p) => ({ fac: p.fac, home: p.home })), names: [chosenFac, m.fac] });
    toast('Ton ami est là. Que le meilleur gagne !');
  } else if (m.k === 'cmd' && G) doCmd(1, m.cmd);
}
async function joinGame() {
  const code = ($('#mp-input').value || '').trim().toUpperCase();
  if (code.length < 4) { lobby('Tape le code à 4 caractères donné par ton ami.', false); return; }
  closeNet();
  lobby('Connexion…', false);
  try { await loadPeer(); } catch (e) { lobby('Pas de connexion Internet : le multijoueur a besoin d\'Internet.', false); return; }
  const peer = new Peer({ debug: 0 });
  NET = { role: 'guest', peer };
  peer.on('error', (err) => { lobby(err.type === 'peer-unavailable' ? 'Aucune partie avec ce code. Vérifie le code avec ton ami.' : 'Erreur de connexion (' + (err.type || err) + ').', false); });
  peer.on('open', () => {
    const conn = peer.connect(PEER_PREFIX + code, { reliable: true, serialization: 'json' });
    NET.conn = conn;
    conn.on('open', () => { lobby('Connecté ! La partie démarre…', false); netSend({ k: 'hello', fac: chosenFac }); });
    conn.on('data', (m) => onGuestData(m));
    conn.on('close', () => onPeerGone());
  });
}
function onPeerGone() {
  if (!NET) return;
  if (G && !G.over) { G.over = true; showEnd(true, 'L\'autre joueur s\'est déconnecté. La partie est terminée.'); }
  else lobby('La connexion est coupée.', false);
  closeNet();
}
// ---- host side: what the guest needs to draw the game
function sendSnap(force) {
  if (!NET || !NET.conn || !NET.conn.open) return;
  const ents = [];
  for (const e of G.ents) {
    if (e.hp <= 0) continue;
    if (e.bldg) ents.push([e.id, TYPE_IDX[e.type], e.owner, -1, e.cx, e.cy, Math.ceil(e.hp), Math.round(e.built * 100), hiddenFrom(e, 1) ? 1 : 0, Math.round((e.tface || 0) * 100)]);
    else ents.push([e.id, TYPE_IDX[e.type], e.owner, Math.round(e.x), Math.round(e.y), Math.ceil(e.hp), Math.round(e.face * 100), Math.round((e.tface ?? e.face) * 100),
      (e.moving ? 1 : 0) | (e.hstate === 'harvest' ? 2 : 0) | (e.shootT > 0 ? 4 : 0) | (hiddenFrom(e, 1) ? 8 : 0) | (e.load && e.load.length ? 16 : 0) | (e.boostT > 0 ? 32 : 0) | ((e.def.stealth || (e.def.burrow && e.still > 2)) && !(e.revealT > 0) ? 64 : 0), Math.round(e.carry || 0)]);
  }
  const q = (p) => ({ b: p.q.bldg && [p.q.bldg.type, Math.round(p.q.bldg.prog * 100), p.q.bldg.ready ? 1 : 0], bw: p.q.bwait.slice(), r: p.q.barr.map((i) => [i.type, Math.round(i.prog * 100)]), w: p.q.weap.map((i) => [i.type, Math.round(i.prog * 100)]), a: p.q.air.map((i) => [i.type, Math.round(i.prog * 100)]) });
  const g = G.players[1];
  const res = []; for (const i of G.resDirty) res.push(i, G.res[i]); G.resDirty.clear();
  netSend({
    k: 'snap', t: Math.round(G.t * 100) / 100, ents, res,
    me: { m: Math.floor(g.money), pw: g.power, pu: g.powerUse, q: q(g), k: g.killed, l: g.lost, s: [Math.round(g.superT), g.superMax, g.superName, Math.round(g.radarT), g.radarMax, g.radarName] },
    rv: (G.reveals || []).filter((r) => r.owner === 1).map((r) => [r.x | 0, r.y | 0, r.r | 0]),
    alive: G.players.map((p) => p.alive), over: G.over, win: G.winner,
    proj: G.proj.map((p) => [p.x0 | 0, p.y0 | 0, p.x1 | 0, p.y1 | 0, Math.round(p.t * 100), Math.round(p.T * 100), p.arc ? 1 : 0, p.img || '', p.def.projScale || 0]),
    ev: G.ev.map((e) => e[0] === 'f' ? ['f', Object.assign({}, e[1], { e: undefined })] : e),
  });
  G.ev = [];
}
// ---- guest side
function onGuestData(m) {
  if (m.k === 'init') {
    $('#mp').classList.add('hidden'); $('#title').classList.add('hidden'); $('#hud').classList.remove('hidden');
    ME = 1;
    resize();
    G = {
      t: 0, diff: 1, ents: [], byId: new Map(), nextId: 1, proj: [], fx: [], over: false, guest: true,
      terrain: Uint8Array.from(m.terrain), res: Uint16Array.from(m.res), occ: new Int32Array(MW * MH), vis: new Uint8Array(MW * MH),
      cam: { x: 0, y: 0, z: 1.6 }, sel: [], amove: false, place: null, tab: 'base', ev: [], snapAt: 0, snapDt: .125, parts: [], decals: [],
      players: m.players.map((pp, i) => Object.assign(mkPlayer(i, pp.fac, false), { home: pp.home })),
    };
    G.cam.z = baseZoom();
    centerOn(G.players[ME].home[0] * CELL, G.players[ME].home[1] * CELL);
    renderTerrain();
    buildSidebar();
    toast(`Tu joues ${FAC_NAME[G.players[ME].fac]} contre ton ami. Bonne chance !`);
  } else if (m.k === 'snap' && G && G.guest) applySnap(m);
}
function applySnap(m) {
  const now = performance.now();
  G.snapDt = clamp((now - (G.snapAt || now - 125)) / 1000, .05, .5);
  G.snapAt = now;
  G.t = m.t;
  const seen = new Set();
  let occChanged = false;
  for (const a of m.ents) {
    const [id, ti, owner] = a, type = TYPES[ti];
    seen.add(id);
    let e = G.byId.get(id);
    if (!e) {
      const def = DEFS[type];
      e = a[3] === -1
        ? { id, type, def, owner, bldg: true, cx: a[4], cy: a[5], w: def.w, h: def.h, x: (a[4] + def.w / 2) * CELL, y: (a[5] + def.h / 2) * CELL }
        : { id, type, def, owner, unit: true, x: a[3], y: a[4], px: a[3], py: a[4], nx: a[3], ny: a[4], anim: 0, order: { t: 'idle' } };
      G.ents.push(e); G.byId.set(id, e);
      if (e.bldg) occChanged = true;
    }
    if (e.bldg) { if (a[6] < e.hp) e.hitT = .15; e.hp = a[6]; e.built = a[7] / 100; e.hid = !!a[8]; e.tface = (a[9] || 0) / 100; }
    else {
      e.px = e.x; e.py = e.y; e.nx = a[3]; e.ny = a[4];
      if (a[5] < e.hp) e.hitT = .15;
      e.hp = a[5]; e.face = a[6] / 100; e.tface = a[7] / 100;
      e.moving = !!(a[8] & 1); e.hstate = a[8] & 2 ? 'harvest' : null; if (a[8] & 4 && !(e.shootT > 0)) e.shootT = .35; e.carry = a[9];
      e.hid = !!(a[8] & 8); e.loaded = !!(a[8] & 16); e.boostT = a[8] & 32 ? 1 : 0; e.still = a[8] & 64 ? 9 : 0;
    }
  }
  for (const e of G.ents) if (!seen.has(e.id)) { e.hp = 0; e.gone = true; G.byId.delete(e.id); if (e.bldg) occChanged = true; }
  G.ents = G.ents.filter((e) => !e.gone);
  G.sel = G.sel.filter((e) => !e.gone);
  if (occChanged) { G.occ.fill(0); for (const e of G.ents) if (e.bldg) for (let y = 0; y < e.h; y++) for (let x = 0; x < e.w; x++) G.occ[idx(e.cx + x, e.cy + y)] = e.id; }
  for (let i = 0; i < m.res.length; i += 2) G.res[m.res[i]] = m.res[i + 1];
  const p = G.players[ME];
  p.money = m.me.m; p.power = m.me.pw; p.powerUse = m.me.pu; p.killed = m.me.k; p.lost = m.me.l;
  p.q.bldg = m.me.q.b ? { type: m.me.q.b[0], prog: m.me.q.b[1] / 100, ready: !!m.me.q.b[2] } : null;
  p.q.bwait = (m.me.q.bw || []).slice();
  p.q.barr = m.me.q.r.map(([type, pr]) => ({ type, prog: pr / 100 }));
  p.q.weap = m.me.q.w.map(([type, pr]) => ({ type, prog: pr / 100 }));
  p.q.air = (m.me.q.a || []).map(([type, pr]) => ({ type, prog: pr / 100 }));
  [p.superT, p.superMax, p.superName, p.radarT, p.radarMax, p.radarName] = m.me.s;
  G.reveals = (m.rv || []).map(([x, y, r]) => ({ owner: ME, x, y, r, until: 1e9 }));
  if (p.q.bldg && p.q.bldg.ready && !G.readyShown) { G.readyShown = true; }
  if (!p.q.bldg) G.readyShown = false;
  m.alive.forEach((a, i) => (G.players[i].alive = a));
  G.proj = m.proj.map((a) => ({ x0: a[0], y0: a[1], x1: a[2], y1: a[3], t: a[4] / 100, T: a[5] / 100, arc: !!a[6], img: a[7], def: { projScale: a[8] } }));
  for (const ev of m.ev) {
    if (ev[0] === 's') snd(ev[1], ev[2], ev[3], ev[4]);
    else if (ev[0] === 'f') G.fx.push(ev[1]);
    else if (ev[0] === 'n' && ev[1] === ME) { toast(ev[2]); if (ev[3]) snd(ev[3], .7); }
  }
  if (m.over && !G.over) { G.over = true; showEnd(m.win === ME); }
}
function guestStep(dt) {
  const k = clamp((performance.now() - G.snapAt) / 1000 / G.snapDt, 0, 1);
  for (const e of G.ents) if (e.unit) { e.x = e.px + (e.nx - e.px) * k; e.y = e.py + (e.ny - e.py) * k; e.anim += dt; }
  for (const pr of G.proj) pr.t = Math.min(pr.T, pr.t + dt);
  for (const f of G.fx) f.t += dt;
  G.fx = G.fx.filter((f) => f.t < f.life);
  G.visT = (G.visT || 0) - dt;
  if (G.visT <= 0) { G.visT = .25; updateVision(); }
}

// ---------------------------------------------------------------- main loop
let last = 0, acc = 0, sideT = 0;
function frame(now) {
  requestAnimationFrame(frame);
  if (!G) { last = now; return; }
  let dt = Math.min(.25, (now - last) / 1000); last = now;
  FDT = Math.min(.05, dt);
  if (G.fling) {
    G.cam.x += G.fling.x * dt; G.cam.y += G.fling.y * dt; clampCam();
    const k = Math.exp(-dt * 4.5); G.fling.x *= k; G.fling.y *= k;
    if (Math.hypot(G.fling.x, G.fling.y) < 8) G.fling = null;
  }
  if (G.demo) demoStep(dt);
  if (G.guest) guestStep(dt);
  else if (!G.paused || NET) {
    acc += dt * (G.speed || 1);
    while (acc >= STEP) { update(STEP); acc -= STEP; }
    if (NET && NET.role === 'host') { G.snapT = (G.snapT || 0) - dt; if (G.snapT <= 0) { G.snapT = .125; sendSnap(); } }
  }
  render();
  if (G.demo) return;
  renderMini();
  sideT -= dt;
  if (sideT <= 0) { sideT = .2; refreshSidebar(); }
}
resize();
loadAssets(() => { $('#loading').textContent = ''; $('#ver').textContent = 'Version ' + (window.GAME_VERSION || ''); startDemo(); requestAnimationFrame(frame); });
// exposed for automated tests
window.__coq = { get G() { return G; }, start, DEFS, orderMove, startBuild, placeBuilding, canPlace, update, render, centerOn };
if ('serviceWorker' in navigator && location.protocol === 'https:') navigator.serviceWorker.register('sw.js').catch(() => {});
