// DIRETOR — monta as cenas de um episódio a partir do cenas.json (gerado por dvh/compilar.py). Nada aqui é específico de um caso.
import { THREE, V, M, S, box, sph, cyl, mesh, G, glow, mix, ss, eo, zz, luz, camera, treme, Pessoa, cena, solto, mostra, pose, cara, boca, roda, cam } from './motor.js';
import * as C from './cenarios.js';
const PELE = { clara: 0xf0c8a4, media: 0xe0ac84, morena: 0xb97a52, escura: 0x8a5638, negra: 0x5e3a28 };
const CAB = { preto: 0x1c1618, castanho: 0x4a2e1e, loiro: 0xb8863a, ruivo: 0xa8482a, grisalho: 0x9a969c, branco: 0xe6e4ea };
const num = c => typeof c == 'string' ? parseInt(c.replace('#', ''), 16) : c;
/* onde a pessoa fica em cada cenário: [x, y, z], atrás de mesa?, sentada? */
const LUGAR = { atelie: [0, .1, -1.75, 1], escritorio: [0, .1, -1.75, 1], delegacia: [0, .1, -1.75, 1], loja: [0, .1, -1.75, 1], cozinha: [0, .1, -1.75, 1], sala: [0, .02, -1.75, 0, 1], esconderijo: [0, 0, -1.5], central: [0, 0, -1.55], obra: [-.2, 0, -1.15], vila: [.15, .12, .5], frente: [0, .12, -.55], palco: [0, 0, -1.4] };
const LUZ0 = { atelie: 'dia', escritorio: 'dia', delegacia: 'noite', loja: 'dia', cozinha: 'dia', sala: 'dia', esconderijo: 'golpe', central: 'golpe', obra: 'tarde', vila: 'tarde', frente: 'tarde', palco: 'noite' };
const FUNDO = { azul: [0x16233f, 0x101a30], amarelo: [0xf0b43a, 0xd8942a], laranja: [0xe8781e, 0xd9640f], roxo: [0x3a1c4e, 0x2a1438], verde: [0x1f5a48, 0x164436], vermelho: [0x7a1c28, 0x5a121c] };
const CLARO = { amarelo: 1, laranja: 1 };
const giro = t => t * 2.4 % 1 < .5;

export function dirige(EP, TL) {
  const P = {}; // elenco
  const usa = new Set(EP.cenas.flatMap(c => [c.quem, c.com, ...(c.presos || [])]).filter(Boolean)); usa.add('helena'); usa.add(EP.capa.cena.quem);
  const elenco = { ...EP.elenco, helena: { helena: 1 } };
  for (const id of usa) {
    const e = elenco[id]; if (!e) throw new Error('sem elenco: ' + id);
    if (e.helena) { P[id] = Pessoa({ skin: 0xb97a52, hair: 0x2a1a14, shirt: 0xe8ecf2, pants: 0x1c2430, hs: 'rabo', paleto: 0x22364f, distintivo: 1, sc: .93 }); continue }
    const x = new Set(e.extras || []), o = { skin: PELE[e.pele] || PELE.media, hair: CAB[e.cabelo] || CAB.preto, shirt: num(e.roupa || '#3fa0a0'), pants: num(e.calca || '#35405a'), hs: e.penteado || 'short', cap: num(e.chapeu || '#2b2f3a'), sc: .93, fat: x.has('forte') ? 1.13 : 1 };
    if (x.has('oculos')) o.glasses = 1; if (x.has('escuros')) o.shades = 1; if (x.has('barba')) o.beard = 1; if (x.has('bigode')) o.bigode = 1; if (x.has('gravata')) o.gravata = 0x1f5fd0; if (x.has('paleto')) o.paleto = 0x2a3550; if (x.has('corrente')) o.chain = 1;
    const p = P[id] = Pessoa(o);
    if (x.has('avental')) { box(.36, .42, .03, M(0xf2ead8, .9), [0, .16, .2], p.u, .03); for (const s of [1, -1]) box(.04, .22, .02, M(0xf2ead8, .9), [s * .14, .42, .18], p.u, .005) }
    if (x.has('cracha')) { box(.16, .21, .015, M(0xf4f6fa, .5), [.02, .2, .245], p.u, .01); box(.16, .06, .018, M(0x1f5fd0, .5), [.02, .275, .246], p.u, .005) }
    if (x.has('headset')) { const m = M(0x15161c, .4); mesh(new THREE.TorusGeometry(.385, .022, 10, 30, Math.PI), m, [0, .02, -.02], p.h); const b = cyl(.11, .11, .09, m, [.365, -.02, 0], p.h); b.rotation.z = Math.PI / 2; const h = cyl(.012, .012, .3, m, [.29, -.17, .19], p.h, 8); h.rotation.set(1.0, 0, .75); sph(.032, m, [.17, -.25, .33], p.h) }
  }
  /* só constrói os cenários usados */
  const cen = {}, quer = new Set(EP.cenas.map(c => c.cenario).filter(Boolean)); quer.add('delegacia'); quer.add('rua');
  for (const c of EP.cenas) { if (c.tipo == 'fachada') quer.add('rua'); if (c.tipo == 'cela') quer.add('cela') }
  for (const n of quer) if (n != 'palco' && C[n]) cen[n] = cena(n, n == 'frente' ? g => C.frente(g, EP.placa || '') : C[n]);
  const pal = {}; const palco = c => pal[c] ||= cena('palco_' + c, C.palco(...FUNDO[c])); for (const c of EP.cenas) if (!c.cenario || c.cenario == 'palco') palco(FUNDO[c.fundo] ? c.fundo : 'azul'); palco('azul'); const cc = EP.capa.cena; if (cc.cenario && cc.cenario != 'palco' && !cen[cc.cenario]) cen[cc.cenario] = cena(cc.cenario, C[cc.cenario]);
  const ras = {}; EP.cenas.forEach((c, i) => { if (c.tipo == 'rastro') ras[c.id] = cena('ras' + i, C.rastro(c.nos)) });
  const fone = solto(C.celular()), nota = solto(C.dinheiro()), fio = solto(C.fio()), mono = solto(C.monofone(S));
  const obj = {}, maoObj = {}; for (const n in C.OBJETOS) { const g = obj[n] = solto(G(S)); C.OBJETOS[n](g); const h = maoObj[n] = solto(G(S)); C.OBJETOS[n](h) }
  const gal = solto(C.galo(S)), mt = C.moto(S); solto(mt.g); obj.galo = gal; obj.moto = mt.g;
  const lanterna = solto(G(S)); { const c = cyl(.05, .035, .26, M(0x14161c, .3), null, lanterna); c.rotation.x = Math.PI / 2; mesh(new THREE.CircleGeometry(.048, 20), glow(0xffffff, 6), [0, 0, .132], lanterna, 0) }
  const TAM = { cartao: .34, dinheiro: .36, caixa: .42, chave: .3, maquininha: .36, celular: .36, casa: .4, carro: .34, documento: .4, qrcode: .36, sacola: .42, alarme: .3, camera: .34 };
  const GIG = { cartao: 1.55, dinheiro: 1.45, caixa: 1.35, chave: 1.3, maquininha: 1.45, celular: 1.5, casa: 1.15, carro: 1.1, documento: 1.4, qrcode: 1.4, sacola: 1.4, alarme: 1.6, camera: 1.6, galo: 2.3, moto: 1.05 };
  const mao = (p, i) => { p.g.updateMatrixWorld(true); return p.arm[i].h.getWorldPosition(V(0, 0, 0)) };
  const pisca = (t, f) => (t + f) % 3.1 < .13;

  const LUZES = {
    dia: o => luz({ ceu: [0x9fd0ff, 0xffffff], hemi: [0xfff0e4, 0x8a6058, 1.0], dir: [0xffe4bc, 2.2, [-3, 4, 4], [0, 1, -1.5], 4], ...o }),
    tarde: o => luz({ ceu: [0x5a7ab8, 0xffb878], nevoa: 0xe8a880, hemi: [0xffe0c8, 0x5a5068, .95], dir: [0xffc888, 2.4, [-4, 5, 6], [0, 1, -1], 7], exp: 1.05, ...o }),
    noite: o => luz({ hemi: [0x7f9cd8, 0x3a2a30, .8], dir: [0xffd8a8, 1.9, [2.5, 3, 4.5], [0, 1, -1.5], 4], a: [0xffb050, 5, .85, 1.45, -.6], b: [0xff4a5a, 3, -1.8, 2.9, -2.2], ...o }),
    triste: o => luz({ hemi: [0x6a88c8, 0x2a2430, .85], dir: [0x9fbcf0, 1.6, [-4, 4, 5], [0, 1, -1.5], 4], a: [0xffa040, 1.5, 1.3, 1.8, -.6], ...o }),
    golpe: o => luz({ hemi: [0x5f7fd0, 0x20141c, .75], dir: [0xbfd4ff, 1.4, [2, 4, 4], [0, 1, -1.5], 4], a: [0xff3040, 8, 1.4, 1.0, .3], b: [0x4f8cff, 6, -1.6, 2.2, -.4], ...o }),
    sirene: (o, t) => luz({ hemi: [0x7f9cd8, 0x20202c, .85], dir: [0xfff0dc, 1.9, [-1.6, 2, 4.5], [0, 1.2, -1.5], 4], a: [giro(t) ? 0xff1828 : 0x2040ff, 14, 1.8, 2, .3], b: [giro(t) ? 0x2040ff : 0xff1828, 9, -1.8, 2, .2], ...o }),
    estudio: (o, t, claro) => claro ? luz({ ceu: [0xf0b43a, 0xffd070], nevoa: 0xf0b43a, hemi: [0xfff0c8, 0xb07020, 1.15], dir: [0xffffff, 2.3, [3, 5, 5], [0, 1, -1], 4], exp: 1.05 }) : luz({ hemi: [0xa8b8e8, 0x2a2440, .85], dir: [0xffffff, 2.0, [2, 4, 5], [0, 1.4, -.5], 4], a: [0xffa040, 6, 1.7, 2.2, 1], b: [0x4f8cff, 7, -1.7, 1.4, 1] }),
  };
  /* poses: devolvem o que muda sobre a pose base. b = boca 0..1 */
  const POSES = {
    parado: () => ({}), fala: (t, b) => ({ L: [.38 + b * .03, .28 + b * .1 + Math.sin(t * 2.3) * .03, .44], R: [-.36, .26 - Math.sin(t * 2.3) * .04, .44] }),
    mesa: () => ({ L: [.28, .13, .5], R: [-.28, .13, .5] }), segura: () => ({ L: [.14, .25, .52], R: [-.14, .23, .5], hL: [1, -.8, 0], hR: [-1, -.8, 0], head: [.14, 0, 0], gy: -.5 }),
    mostra: () => ({ L: [.38, .52, .5], hL: [1, -.6, 0], R: [-.34, .14, .36] }), telefone: () => ({ L: [.42, .8, .16], hL: [1, -.6, -.1], R: [-.3, .18, .42] }), aponta: () => ({ L: [.24, .52, .58], R: [-.34, .14, .38] }),
    pensa: (t) => ({ R: [-.12, .57, .46], hR: [-1, -.6, 0], L: [.24, .14, .46], gx: .6, gy: .6, head: [-.08, .18, .08] }), bracos: () => ({ L: [-.08, .26, .36], R: [.08, .2, .36], hL: [1, -.6, 0], hR: [-1, -.6, 0] }),
    rendido: () => ({ L: [.46, .86, .12], R: [-.46, .86, .12], hL: [1, -.3, 0], hR: [-1, -.3, 0] }), comemora: t => ({ L: [.42, .86 + Math.sin(t * 9) * .05, .2], R: [-.42, .86 - Math.sin(t * 9) * .05, .2], hL: [1, -.2, 0], hR: [-1, -.2, 0], head: [-.06, 0, Math.sin(t * 6) * .05] }),
    abatido: () => ({ L: [.2, .13, .5], R: [-.2, .13, .5], lean: .12, head: [.22, 0, .03], gy: -.6 }), digita: t => ({ L: [.14, .3 + Math.max(0, Math.sin(t * 13)) * .03, .5], R: [-.12, .3 + Math.max(0, -Math.sin(t * 13)) * .03, .5], hL: [1, -.8, 0], hR: [-1, -.8, 0], head: [.22, 0, 0], gy: -.6 }),
    calado: () => ({ R: [-.02, .66, .45], hR: [-1, -.5, 0] }), caminha: t => ({ fL: [.14, .1 + Math.max(0, Math.sin(t * 7)) * .08, Math.cos(t * 7) * .2], fR: [-.14, .1 + Math.max(0, -Math.sin(t * 7)) * .08, -Math.cos(t * 7) * .2], L: [.34, .0, -Math.cos(t * 7) * .2], R: [-.34, .0, Math.cos(t * 7) * .2] }),
  };
  const semMao = new Set(['telefone', 'rendido', 'comemora', 'bracos', 'caminha']);
  function atua(id, c, u, k, t, extra = {}) { // coloca expressão, pose e boca
    const p = P[id], b = c.falando == id ? boca(TL, c.fala, t) : 0, cs = (c.cara || 'serio').split('>'), i = cs.length > 1 && k > (c.vira ?? .5) ? 1 : 0; let f = { ...cara[cs[i]] || cara.serio }; if (f.mo && f.lid == null) f.lid = .1; if (f.lid > .36) f.lid = .36;
    const q = (POSES[c.pose] || POSES.parado)(t, b), h = q.head || [0, 0, 0], sent = extra.sentado; if (b > .02 || c.falando == id) { f.mo = b * .72; f.mw = Math.min(f.mw || 1, 1.2) } if (pisca(t, id.length)) f.lid = .97;
    p.set({ ...(sent ? pose.sentado({}) : pose.parado({ R: [-.36, -.04, .1], L: [.36, -.04, .1] })), ...f, ...q, ...extra.pose, head: [h[0] + Math.sin(t * 3.1) * .022 * (1 + b * 1.5), h[1] + Math.sin(t * 1.5 + id.length) * .05 + (extra.vira || 0), h[2] + Math.sin(t * 2.2) * .015] }); return p
  }
  function naMao(c, id, t) { // objeto na mão ou telefone no ouvido
    const p = P[id]; if (c.pose == 'telefone') { mono.visible = true; p.h.updateMatrixWorld(true); mono.position.copy(p.h.localToWorld(V(.41, -.06, .06))); mono.rotation.set(-.25, -Math.PI / 2 + .25 + p.g.rotation.y, .12); return }
    const o = maoObj[c.objeto]; if (!o || semMao.has(c.pose)) return; o.visible = true; const s = TAM[c.objeto] || .35, a = mao(p, 0), dois = c.pose == 'segura' || c.pose == 'digita'; if (dois) a.lerp(mao(p, 1), .5); o.scale.setScalar(s); o.position.set(a.x, a.y + (dois ? .08 : .16), a.z + .06); o.rotation.set(-.12, p.g.rotation.y + .12, .06)
  }
  const TIPOS = {
    pessoa(c, u, D, k, t) {
      const n = c.cenario || 'delegacia', L = LUGAR[n] || LUGAR.palco, ce = n == 'palco' ? palco(FUNDO[c.fundo] ? c.fundo : 'azul') : cen[n], p = P[c.quem]; mostra(ce, p); prepara(n, ce, t); p.at(L[0], L[1], L[2], n == 'vila' ? -.35 : 0); atua(c.quem, c, u, k, t, { sentado: L[4] }); naMao(c, c.quem, t);
      if (n == 'palco' && !c.luz) LUZES.estudio({}, t, CLARO[c.fundo]); else (LUZES[c.luz || LUZ0[n]] || LUZES.dia)({}, t);
      const y = L[1] + (L[4] ? -.2 : 0), alto = (p.o.hs == 'bun' || p.o.hs == 'capacete') ? .09 : 0, dist = { perto: 2.75, medio: 3.5, aberto: 4.8 }[c.camera || 'perto'], x = L[0], z = L[2], dy = dist > 3 ? -.06 : 0, w = c.lado == 'esq' ? -.5 : .4;
      const fim = [x + w * .1, y + 1.52, z + dist, x, y + 1.42 + alto + dy, z, 42], ini = [x + w, y + 1.6, z + dist * 1.22, x, y + 1.4 + alto + dy, z, 42]; if (c.afasta) camera(fim, ini, ss(k)); else camera(ini, fim, ss(k)); if (c.treme) treme(t, .035 * Math.exp(-Math.max(0, u - D * (c.vira ?? 0)) * 5) * (k >= (c.vira ?? 0)))
    },
    dupla(c, u, D, k, t) {
      const n = c.cenario || 'delegacia', ce = n == 'palco' ? palco(FUNDO[c.fundo] ? c.fundo : 'azul') : cen[n], a = P[c.quem], b = P[c.com], z = { sala: -.35, frente: -.6, vila: .4, palco: -1.2, esconderijo: -.1, central: -.1, obra: -.6 }[n] ?? .15, y = (LUGAR[n] || [0, 0])[1] * (n == 'frente' || n == 'vila' ? 1 : 0); mostra(ce, a, b); prepara(n, ce, t); const pr = c.acao == 'prende', en = c.acao == 'entrega';
      a.at(-.52, y, z, pr ? 1.25 : .75); b.at(.52, y, z, -.75); const q = ss((u - .3) / .5);
      atua(c.quem, c, u, k, t, { vira: pr ? 0 : -.2, pose: pr ? { L: [.12, .5, .5], R: [-.1, .46, .5], fL: [.16, .1, .2], fR: [-.16, .1, -.15] } : en ? { L: [.14, mix(.1, .36, q), .52], R: [-.34, 0, .1] } : {} });
      atua(c.com, { ...c, cara: c.cara2 || (pr ? 'choque' : 'serio'), pose: pr ? 'rendido' : c.pose2 || 'parado' }, u, k, t, { vira: pr ? 0 : .2, pose: en ? { R: [-.14, .34, mix(.36, .52, q)], L: [.34, 0, .1] } : {} });
      if (pr) { lanterna.visible = true; const w = mao(a, 0); lanterna.position.set(w.x + .1, w.y + .03, w.z + .06); lanterna.rotation.set(0, 1.3, 0) } if (en) { const o = maoObj[c.objeto] || maoObj.caixa, v = mao(a, 0).lerp(mao(b, 1), .5); o.visible = true; o.scale.setScalar(TAM[c.objeto] || .4); o.position.set(v.x, v.y + .08, v.z + .05); o.rotation.set(-.1, .1, 0) }
      if (n == 'palco' && !c.luz && !pr) LUZES.estudio({}, t, CLARO[c.fundo]); else (LUZES[c.luz || (pr ? 'sirene' : LUZ0[n])] || LUZES.dia)({}, t); camera([.55, y + 1.7, z + 4.6, 0, y + 1.42, z, 42], [.1, y + 1.62, z + 3.75, 0, y + 1.42, z, 42], ss(k)); if (pr) treme(t, .05 * Math.exp(-u * 5))
    },
    celular(c, u, D, k, t) {
      mostra(palco('azul')); fone.visible = true; fone.position.set(0, 1.42, 0); fone.rotation.set(-.03, mix(.2, -.08, ss(k)), 0); const n = c.msgs.length, on = c.msgs.map((m, i) => u >= (m.em ?? i / n * .8) * D + (i ? .15 : .1)), vis = c.msgs.filter((m, i) => on[i]), falta = vis.length < n && !c.msgs[vis.length].eu;
      fone.tela({ nome: c.nome, foto: c.foto || 'cinza', sub: c.sub || (falta ? 'digitando...' : 'online'), msgs: vis.map(m => ({ eu: m.eu ? 1 : 0, txt: m.txt, cor: { vermelho: '#b02838', verde: '#1f6f55', azul: '#1f5fb0' }[m.cor] })), digitando: falta ? 1 + (u * 5 % 3 | 0) : 0 });
      const p = c.luz == 'sirene'; luz({ hemi: [0x5f7fc0, 0x2a1c22, .55], dir: [0x9fc0ff, 1.1, [-3, 4, 4], [0, 1, -1.5], 3.5], a: p ? [giro(t) ? 0xff1828 : 0x2040ff, 14, 1.6, 2, 1.2] : [c.luz == 'golpe' ? 0xff3040 : 0xffb33a, 4 + 5 * k, 1.6, 2, 1.2], b: [0x4f8cff, 6, -1.6, 1.5, 1] }); camera([.3, 1.7, 4.7, 0, 1.6, 0, 38], [-.05, 1.72, 4.2, 0, 1.63, 0, 38], ss(k)); if (c.luz == 'golpe') treme(t, .008 * k)
    },
    saldo(c, u, D, k, t) {
      mostra(palco('azul')); fone.visible = true; fone.position.set(0, 1.42, 0); fone.rotation.set(-.03, mix(.3, -.08, ss(k)), 0); const q = ss((u - .3) / Math.max(.6, D - 1.1)), n = mix(c.de, c.para, q), cai = c.para < c.de, L = c.linhas || []; fone.tela({ rotulo: c.rotulo || 'Saldo da conta', saldo: 'R$ ' + Math.round(n).toLocaleString('pt-BR') + ',00', cor: !cai ? '#5bff9a' : n < c.de * .05 + 1 ? '#ff4a5a' : n < c.de / 2 ? '#ffb33a' : '#5bff9a', linhas: L.slice(0, Math.ceil(cai || L.length ? q * L.length + .001 : 0)) });
      luz({ hemi: [0x5f7fc0, 0x2a1c22, .55], dir: [0x9fc0ff, 1.1, [-3, 4, 4], [0, 1, -1.5], 3.5], a: [cai ? 0xff3040 : 0x40e080, 7 * k, 1.4, 2, 1.2], b: [0x4f8cff, 6, -1.6, 1.5, 1] }); camera([.5, 1.65, 4.8, 0, 1.58, 0, 38], [-.05, 1.72, 4.2, 0, 1.63, 0, 38], ss(k)); if (cai) treme(t, .012 * k)
    },
    objeto(c, u, D, k, t) {
      const f = FUNDO[c.fundo] ? c.fundo : 'roxo', o = obj[c.objeto]; mostra(palco(f)); o.visible = true; const s = (GIG[c.objeto] || 1.4) * eo(u / .32) + .001, q = Math.sin(t * 1.4) * .04; o.scale.setScalar(s); o.rotation.set(0, mix(-.55, .3, ss(k)), 0); o.position.set(0, 1.45 + q, -.8);
      if (c.objeto == 'galo') { o.position.set(0, .4, -1); gal.canta(ss((u - .4) / .25) * (1 - ss((u - 2) / .3))) } if (c.objeto == 'moto') { o.position.set(.05, .75, -.9); mt.anda(t * 2) } if (c.objeto == 'dinheiro') { nota.visible = true; nota.voa(t, [-1.3, .4, -.6], [1.3, 3.2, -.4], .5, .5, 1) } if (['caixa', 'casa', 'carro', 'dinheiro', 'sacola', 'alarme'].includes(c.objeto)) o.rotation.x = .16;
      if (c.luz == 'sirene') LUZES.sirene({}, t); else LUZES.estudio({}, t, CLARO[f]); camera([.2, 1.75, 4.1, 0, 1.6, -.8, 40], [0, 1.65, 3.3, 0, 1.58, -.8, 40], ss(k)); if (c.treme) treme(t, .03 * Math.exp(-u * 4))
    },
    rastro(c, u, D, k, t) {
      const r = ras[c.id], n = c.nos.length; mostra(r); const a = ss(u / D) * (n - 1 + .1); r.anda(t, Math.floor(a + .15)); luz({ ceu: [0x050914, 0x0e1a38], nevoa: 0x0c1730, hemi: [0x5f8fe0, 0x101830, .7], dir: [0x9fc0ff, 1, [2, 5, 4], [0, 1, -a * 2.6], 6], a: [a > n - 1.4 ? 0xff2030 : 0x4f8cff, 10, 0, 2.2, -a * 2.6 + 1.5] }); const z = -a * 2.6, x = -.42 * Math.cos(a * Math.PI); camera([x * .5, 2.35, z + 4.7, x * .75, 1.3, z - .3, 42])
    },
    fachada(c, u, D, k, t) {
      const r = cen.rua; mostra(r); r.chuva(t); const a = t * 2.2 % 1 < .5; r.lr.emissiveIntensity = a ? 6 : .3; r.lb.emissiveIntensity = a ? .3 : 6; const f = !c.calma && (u < .12 || u > .2 && u < .26) ? 3 : 0; luz({ ceu: [0x060a18, 0x22386a], hemi: [0x6f90d8, 0x1c2030, .8 + f], dir: [0x9fc0ff, 1.2, [-4, 7, 6], [0, 2, -1], 8], a: [a ? 0xff1828 : 0x2040ff, 40, -2, 2.6, 3.6], b: [0xffb45a, 16, 0, 2.4, 0] }); if (c.calma) camera([.4, 1.5, 9, 0, 2.7, -2, 42], [0, 1.6, 8, 0, 2.7, -2, 42], ss(k)); else camera([1.6, 1.2, 11, 0, 3.0, -2, 42], [.6, 1.5, 9, 0, 3.1, -2, 42], ss(k))
    },
    cela(c, u, D, k, t) {
      const L = c.presos, um = L.length == 1; mostra(cen.cela, ...L.map(i => P[i])); L.slice(0, 2).forEach((id, i) => { P[id].at(um ? .22 : i ? -.74 : .27, 0, i ? -1.0 : -.75, 0); atua(id, { cara: 'triste', pose: 'parado' }, u, k, t, { pose: i ? { L: [.12, .1, .3], R: [-.12, .1, .3], head: [.16, .08, 0] } : { L: [.2, .62, .62], R: [-.2, .62, .62], hL: [.8, -.8, 0], hR: [-.8, -.8, 0] } }) });
      luz({ hemi: [0x8fa8e0, 0x2a2a3a, 1.2], dir: [0xcfe0ff, 3.6, [1.5, 6, 4.5], [0, 1, -.8], 4], a: [0xffb050, 3, -1.6, 2, 1] }); const x = um ? .2 : -.2; camera([um ? .5 : -.12, 1.6, 4.0, x, 1.42, -.8, 40], [um ? .22 : -.12, 1.55, um ? 3.0 : 3.3, x, 1.42, -.8, 40], ss(k))
    },
  };
  function prepara(n, c, t) { if (n == 'esconderijo') c.telas.forEach(m => m.emissiveIntensity = .6 + .4 * Math.sin(t * 2 + m.f)); if (c.jan) { c.jan.emissive.set(0xbfe0ff); c.jan.emissiveIntensity = 1 } if (n == 'central') c.mesa.visible = false; if (n == 'vila') c.galo.visible = false; if (n == 'atelie') c.mono.visible = true; if (n == 'frente') c.moto.g.visible = false }
  const planos = {}; for (const c of EP.cenas) { if (!TIPOS[c.tipo]) throw new Error('tipo desconhecido: ' + c.tipo); planos[c.id] = (u, D, k, t) => TIPOS[c.tipo](c, u, D, k, t) }
  planos.capa = () => { const c = { cara: 'choque', pose: 'fala', cenario: 'palco', ...EP.capa.cena, tipo: 'pessoa', camera: 'perto' }; TIPOS.pessoa(c, 1, 2, 1, 1.3); const L = LUGAR[c.cenario] || LUGAR.palco, y = L[1] + (L[4] ? -.2 : 0); camera([L[0] + .08, y + 1.45, L[2] + 2.55, L[0] + .04, y + 1.13, L[2], 44]) };
  roda(TL, planos)
}
