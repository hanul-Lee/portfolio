#!/usr/bin/env node
/*
 * 제출용 포트폴리오 PDF 생성기
 * - 문구와 이미지는 src/content/projects.json(웹과 같은 데이터)에서 가져온다.
 * - 1920×1080 가로 페이지, Pretendard를 명시적으로 로드해 PDF에 임베딩.
 * - 결과: output/portfolio-pdf/portfolio.html → 이한울_포트폴리오.pdf
 *
 * 사용: npm run pdf
 */
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const { chromium } = require('playwright');
const os = require('os');
const { pathToFileURL } = require('url');

const ROOT = path.resolve(__dirname, '..');
const SRC = path.join(ROOT, 'src');
const OUT_DIR = path.join(ROOT, 'output', 'portfolio-pdf');
const HTML_PATH = path.join(OUT_DIR, 'portfolio.html');
const PDF_NAME = '이한울_포트폴리오.pdf';
const CHROME = process.env.CHROME_BIN || process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const SITE = 'https://hanul-lee.github.io/portfolio/';

const data = JSON.parse(fs.readFileSync(path.join(SRC, 'content', 'projects.json'), 'utf8'));
const P = data.projects;
const C = data.caseStudies;
const metadata = JSON.parse(fs.readFileSync(path.join(SRC, 'content', 'page-meta.json'), 'utf8'));
fs.mkdirSync(OUT_DIR, { recursive: true });

// ---------- helpers ----------
const esc = (s = '') => String(s)
  .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

/** 웹용 2560w 이미지는 1920w 변형이 있으면 그것을 쓴다(PDF 용량 절감). */
function asset(rel) {
  let r = rel;
  const smaller = r.replace(/-(2[0-9]{3})w\.webp$/, '-1920w.webp');
  if (smaller !== r && fs.existsSync(path.join(SRC, smaller))) r = smaller;
  const abs = path.join(SRC, r);
  if (!fs.existsSync(abs)) throw new Error(`이미지 없음: ${r}`);
  // Chrome은 WebP를 PDF에 무손실로 다시 넣어 용량이 커진다. JPEG는 그대로 들어가므로 미리 변환해 둔다.
  if (r.endsWith('.webp')) {
    const jpg = path.join(OUT_DIR, 'img', r.replace(/\//g, '__').replace(/\.webp$/, '.jpg'));
    if (!fs.existsSync(jpg) || fs.statSync(jpg).mtimeMs < fs.statSync(abs).mtimeMs) {
      fs.mkdirSync(path.dirname(jpg), { recursive: true });
      execFileSync('sips', ['-s', 'format', 'jpeg', '-s', 'formatOptions', '88', abs, '--out', jpg], { stdio: 'ignore' });
    }
    return path.relative(OUT_DIR, jpg).split(path.sep).join('/');
  }
  return path.relative(OUT_DIR, abs).split(path.sep).join('/');
}
const img = (rel, alt = '', cls = '') => `<img class="${cls}" src="${asset(rel)}" alt="${esc(alt)}">`;

function splitTitle(t) {
  const [main, sub] = t.split(/\s*\|\s*/);
  return sub ? `${esc(main)}<span class="sub">${esc(sub)}</span>` : esc(main);
}

const SHORT = {
  tbm: '현장 안전 기록(TBM)',
  pet: '댕냥실록',
  dashboard: '비용·인원 ERP 대시보드',
  settle: '카카오톡 정산하기 리디자인',
  designsystem: '공통 UI 기준과 AI 작업 방식',
  platform: '지도 기반 통합 관리 플랫폼',
  measure: '구조물 현장 측정·관리 플랫폼',
  intranet: '회의실 예약·근태 신청 모바일 인트라넷',
  responsive: 'TESCOM 반응형 웹 리뉴얼',
  skyautonet: 'SkyAutoNet 웹 콘텐츠 설계',
};
const REWORKED = new Set(['tbm', 'dashboard', 'measure', 'intranet', 'designsystem']);
const FEATURED = ['tbm', 'pet', 'dashboard', 'settle', 'designsystem'];
const MORE = ['platform', 'measure', 'intranet', 'responsive', 'skyautonet'];

// ---------- page frame ----------
const pages = [];
/** kind: 'cover' | 'plain' | 'content'. content 페이지는 머리말·꼬리말을 가진다. */
function page(body, { key, label = '', cls = '', style = '', id = '' } = {}) {
  pages.push({ body, key, label, cls, style, id: id || `page-${pages.length + 1}` });
}

function frame(pg, n, total) {
  if (pg.cls.includes('bare')) {
    return `<section id="${pg.id}" class="page ${pg.cls}" style="${pg.style}">${pg.body}</section>`;
  }
  return `<section id="${pg.id}" class="page ${pg.cls}" style="${pg.style}">
  <header class="pg-head"><div><a class="wordmark" href="#cover">HANUL<span></span></a><span>${esc(pg.label)}</span></div><nav><a href="#about">소개</a><a href="#contents">목차 ↗</a></nav></header>
  <div class="pg-body">${pg.body}</div>
  <footer class="pg-foot"><div>${pg.key && P[pg.key] ? `<a href="${SITE}project-${pg.key}.html">프로젝트 상세 보기 ↗</a>${externalActions(pg.key)}` : '<span>이한울 · UX/UI Designer</span>'}</div><span class="num">${String(n).padStart(2, '0')}<i> / ${String(total).padStart(2, '0')}</i></span></footer>
</section>`;
}

function externalActions(k) {
  return (metadata[k]?.actions || []).filter(a => /^https:\/\//.test(a.href))
    .map(a => `<a href="${esc(a.href)}">${esc(a.label)} ↗</a>`).join('');
}

function contacts() {
  return `<div class="cv-bottom">
    <a href="mailto:hanul.designer@gmail.com"><span>Email</span>hanul.designer@gmail.com <i>↗</i></a>
    <a href="tel:+821092718997"><span>Phone</span>010 9271 8997 <i>↗</i></a>
    <a href="${SITE}"><span>Portfolio website</span>hanul-lee.github.io/portfolio <i>↗</i></a>
  </div>`;
}

// ---------- blocks ----------
const label = (t) => `<div class="label">${esc(t)}</div>`;
const notice = (k) => REWORKED.has(k) ? '<span class="notice">공개용 재가공 · 가상 데이터</span>' : '';

function factRows(rows, cls = '') {
  return `<dl class="facts ${cls}">${rows.map(([a, b]) => `<div><dt>${esc(a)}</dt><dd>${esc(b)}</dd></div>`).join('')}</dl>`;
}
function steps(list, cls = '') {
  return `<ol class="steps ${cls}">${list.map(([a, b, c]) => `<li><div class="step-k">${esc(a)}</div><h4>${esc(b)}</h4>${c ? `<p>${esc(c)}</p>` : ''}</li>`).join('')}</ol>`;
}
function numbered(list) {
  return `<ol class="numbered">${list.map(([n, t, d]) => `<li><span class="n">${esc(n)}</span><div><h4>${esc(t)}</h4><p>${esc(d)}</p></div></li>`).join('')}</ol>`;
}
function proposals(items, title) {
  return `<div class="proposals">${title ? `<h3>${esc(title)}</h3>` : ''}<ul>${items.map(([t, d]) => `<li><h4>${esc(t)}</h4><p>${esc(d)}</p></li>`).join('')}</ul></div>`;
}
function compareTable(rows, cols) {
  return `<table class="compare">${cols ? `<thead><tr>${cols.map((c) => `<th>${esc(c)}</th>`).join('')}</tr></thead>` : ''}<tbody>${rows.map(([a, b, pick]) => `<tr class="${pick ? 'pick' : ''}"><td>${esc(a)}${pick ? '<span class="pick-tag">선택</span>' : ''}</td><td>${esc(b)}</td></tr>`).join('')}</tbody></table>`;
}
function figure(rel, cap, cls = '') {
  return `<figure class="${cls}">${img(rel, cap)}${cap ? `<figcaption>${esc(cap)}</figcaption>` : ''}</figure>`;
}
function phones(list, cls = '') {
  return `<div class="phones ${cls}">${list.map(([rel, cap]) => `<figure class="phone">${img(rel, cap)}${cap ? `<figcaption>${esc(cap)}</figcaption>` : ''}</figure>`).join('')}</div>`;
}
function headline(lbl, title, text) {
  return `<div class="headline">${label(lbl)}<h2>${esc(title)}</h2>${text ? `<p class="lede">${esc(text)}</p>` : ''}</div>`;
}

// ---------- project pages ----------
function opener(k, visual) {
  const p = P[k];
  const meta = [['기간', p.period], ['역할', p.role], ['담당 범위', p.contribution], ['협업', p.team || '개인 작업'], ['단계', p.stage]];
  page(`
  <div class="op-text">
    <div class="op-no">PROJECT ${esc(p.no)} <span>${esc(p.type)}</span></div>
    <h1>${splitTitle(p.title)}</h1>
    <p class="op-lead">${esc(p.lead.split('공개')[0].trim())}</p>
    ${notice(k)}
    <div class="op-outcomes">${p.outcomes.map(([a, b]) => `<div><span>${esc(a)}</span><b>${esc(b)}</b></div>`).join('')}</div>
    <dl class="op-meta">${meta.map(([a, b]) => `<div><dt>${a}</dt><dd>${esc(b)}</dd></div>`).join('')}</dl>
  </div>
  <div class="op-visual">${visual}</div>`, {
    key: k, label: `${p.no} · ${SHORT[k]}`, cls: 'opener', id: `project-${k}`,
    style: `--pbg:${p.bg};--pink:${p.ink};--pacc:${p.accent};--ptext:${p.textAccent}`,
  });
}

function problemPage(k, { flow, extra, context } = {}) {
  const p = P[k], cs = C[k];
  const ctx = context && cs.context
    ? `<div class="ctx">${cs.context.map(([a, b]) => `<div><span>${esc(a)}</span>${esc(b)}</div>`).join('')}</div>` : '';
  page(`
  <div class="prob-top">
    <div class="prob-q">${label('해결할 문제')}<blockquote>${esc(p.problem)}</blockquote><p class="detail">${esc(p.detail)}</p></div>
    <div class="prob-facts">${factRows(cs.briefFacts, 'big')}</div>
  </div>
  ${flow ? `<div class="prob-flow">${label(flow.label)}<h3>${esc(flow.title)}</h3>${steps(flow.steps)}</div>` : ''}
  ${extra || ''}
  ${ctx}`, { key: k, label: `${p.no} · ${SHORT[k]} — 문제와 결정`, style: pstyle(p) });
}

const pstyle = (p) => `--ptext:${p.textAccent};--pacc:${p.accent};--pbg:${p.bg};--pink:${p.ink}`;

function contentPage(k, sub, body) {
  const p = P[k];
  page(body, { key: k, label: `${p.no} · ${SHORT[k]} — ${sub}`, style: pstyle(p) });
}

// ===== 1. 표지 =====
page(`
  <div class="cv-top"><a class="wordmark" href="#contents">HANUL<span></span></a><span>UX/UI Designer Portfolio <b>2026</b></span></div>
  <div class="cover-grid">
    <div class="cv-main">
      <h1>복잡한 규칙을,<br>매일 쓰는<br><em>쉬운 화면으로.</em></h1>
      <p class="cv-who"><b>이한울</b> UX/UI 디자이너 · 실무 6년</p>
      <a class="cover-index" href="#contents">프로젝트 살펴보기 <span>↗</span></a>
    </div>
    <div class="cover-work">
      <div class="cover-phones">${img('assets/cases/public-concepts/tbm-home.svg', '현장 안전 기록 모바일 화면')}${img(C.pet.finalVisual[0], '댕냥실록 모바일 화면')}</div>
      <div class="cover-desktop">${img(C.dashboard.heroVisual[0], '비용·인원 ERP 대시보드')}</div>
      <div class="cover-caption">모바일 기록에서 업무 대시보드까지<span>선택한 프로젝트 01 / 02 / 03</span></div>
    </div>
  </div>
  ${contacts()}`, { cls: 'cover bare', id: 'cover', label: '표지' });

// ===== 2. 소개 · 목차 (번호는 나중에 채움) =====
const introIndex = pages.length;
page('', { cls: 'intro', label: '소개 · 경력', id: 'about' });
const contentsIndex = pages.length;
page('', { cls: 'contents', label: '프로젝트 목차', id: 'contents' });

// ===== 주요 프로젝트 =====
const startPage = {};

// --- TBM ---
startPage.tbm = pages.length + 1;
{
  const k = 'tbm', cs = C[k];
  opener(k, phones([
    ['assets/cases/public-concepts/tbm-home.svg'],
    ['assets/cases/public-concepts/tbm-record.svg'],
    ['assets/cases/public-concepts/tbm-saved.svg'],
  ], 'op-phones'));
  problemPage(k, { flow: cs.storyFlow, context: true });
  contentPage(k, '모바일 일지 설계', `
    <div class="split s-5-7">
      <div>${headline(cs.strategyLabel, cs.strategyHeadline, cs.uiText)}${numbered(cs.strategies)}</div>
      ${phones([
        ['assets/cases/public-concepts/tbm-record.svg', '오늘의 안전 기록'],
        ['assets/cases/public-concepts/tbm-profile.svg', '내 확인 표시 등록'],
        ['assets/cases/public-concepts/tbm-saved.svg', '저장 완료'],
      ], 'tint')}
    </div>`);
  contentPage(k, '자료 확인까지 확장', `
    <div class="split s-5-7">
      <div>${headline(cs.impact.label, cs.impact.title, cs.documentStory.problemText)}
        <div class="ba"><div><span>이전</span>${esc(cs.impact.before)}</div><i>→</i><div class="after"><span>이후</span>${esc(cs.impact.after)}</div></div>
        ${factRows(cs.impact.facts.slice(1))}
      </div>
      <div class="stack">${figure(cs.impact.visual[0], cs.documentStory.screenTitle, 'shadow')}</div>
    </div>`);
  contentPage(k, '상태 설계와 다음 개선', `
    ${headline(cs.stateCompare.label, cs.stateCompare.title, cs.stateCompare.intro)}
    <div class="grid3 states-imgs">${cs.stateCompare.items.map(([rel, t, d]) => `<figure class="shadow">${img(rel, t)}<figcaption><b>${esc(t)}</b> ${esc(d)}</figcaption></figure>`).join('')}</div>
    <div class="split s-6-6 tight">
      ${proposals(cs.proposals.items.slice(0, 2), cs.proposals.title)}
      <div class="callout">${label('검증 계획')}<h4>${esc(cs.documentStory.resultTitle)}</h4><p>${esc(cs.documentStory.resultText)}</p></div>
    </div>`);
}

// --- 댕냥실록 ---
startPage.pet = pages.length + 1;
{
  const k = 'pet', cs = C[k];
  opener(k, `<img class="op-wide" src="${asset('assets/cases/pet-screens-2180w.webp')}" alt="댕냥실록 주요 화면">`);
  const it = cs.iteration;
  problemPage(k, {
    extra: `<div class="iter">
      <figure>${img(it.initialImage, '초기 홈')}<figcaption><b>초기</b> ${esc(it.initial)}</figcaption></figure>
      <div class="iter-mid">${label('피드백과 결정')}<p>${esc(it.feedback)}</p><i>→</i></div>
      <figure>${img(it.finalImage, '최종 홈')}<figcaption><b>최종</b> ${esc(it.final)}</figcaption></figure>
    </div>`,
  });
  contentPage(k, '홈과 입력 설계', `
    <div class="split s-7-5">
      <div>${headline(cs.strategyLabel, cs.strategyHeadline, cs.uiText)}${numbered(cs.strategies)}
        <div class="mt">${label(cs.rationale.label)}<h3>${esc(cs.rationale.title)}</h3>${compareTable(cs.rationale.rows)}</div>
      </div>
      ${phones([[cs.finalVisual[0], cs.finalVisual[1]]], 'tint single')}
    </div>`);
  contentPage(k, '출시와 다음 개선', `
    <div class="split s-7-5">
      <div class="stack">${figure(cs.visuals[0][0], '비주얼 시스템 · 브랜드 컬러와 카드 레이아웃을 적용한 주요 화면', 'shadow')}
        <div class="quote"><blockquote>${esc(cs.impact.feedback.text)}</blockquote><p>${esc(cs.impact.feedback.context)}</p></div>
      </div>
      <div>${headline(cs.impact.label, cs.impact.title)}${factRows(cs.impact.facts)}
        ${proposals(cs.proposals.items, cs.proposals.title)}
      </div>
    </div>`);
}

// --- ERP 대시보드 ---
startPage.dashboard = pages.length + 1;
{
  const k = 'dashboard', cs = C[k];
  opener(k, `<img class="op-wide shadow" src="${asset(cs.heroVisual[0])}" alt="${esc(cs.heroVisual[1])}">`);
  problemPage(k, { flow: cs.storyFlow, context: true });
  contentPage(k, '조회 범위와 정보 위계', `
    <div class="split s-5-7">
      <div>${headline(cs.strategyLabel, cs.strategyHeadline, cs.uiText)}${numbered(cs.strategies)}</div>
      <div class="stack">${figure(cs.visuals[0][0], cs.visuals[0][1], 'shadow')}</div>
    </div>`);
  contentPage(k, '매체와 분리한 구조', `
    <div class="split s-6-6">
      <div>${headline(cs.rationale.label, cs.rationale.title, cs.rationale.intro)}${compareTable(cs.rationale.rows)}
        <p class="note">${esc(cs.rationale.note)}</p>
        ${proposals(cs.proposals.items, cs.proposals.title)}
      </div>
      <div class="stack">${figure(cs.visuals[1][0], cs.visuals[1][1], 'shadow')}</div>
    </div>`);
}

// --- 정산 리디자인 ---
startPage.settle = pages.length + 1;
{
  const k = 'settle', cs = C[k];
  const sf = cs.screenFlow.groups;
  opener(k, phones([[sf[0].frames[0][0]], [sf[0].frames[1][0]], [sf[1].frames[2][0]]], 'op-phones'));
  const rf = cs.reframe;
  problemPage(k, {
    extra: `<div class="reframe">${label(rf.label)}<h3>${esc(rf.title)}</h3>
      <div class="grid3">${[rf.request, rf.observed, rf.result].map((t, i) => `<div class="rf-card ${i === 2 ? 'goal' : ''}"><span>${esc(rf.labels[i])}</span><p>${esc(t)}</p></div>`).join('')}</div></div>`,
    context: true,
  });
  const st = cs.inputStates;
  contentPage(k, '정산 규칙', `
    <div class="split s-6-6">
      <div>${headline(cs.strategyLabel, cs.strategyHeadline)}${numbered(cs.strategies)}</div>
      <div>${label(st.label)}<h3>${esc(st.title)}</h3><p class="small">${esc(st.intro)}</p>
        <div class="field-states amount">${st.states.map(([n, v, c, d]) => `<div class="fs"><span class="fs-name">${esc(n)}</span><div class="fs-box ${c}">${esc(v)}</div><p>${esc(d)}</p></div>`).join('')}</div>
        ${factRows(st.reuse, 'mono')}
      </div>
    </div>`);
  for (let part = 0; part < 2; part++) {
    contentPage(k, `화면 흐름 ${part + 1} / 2`, `
      ${headline(cs.solutionLabel, part === 0 ? '금액을 정하고, 요청을 공유하기' : '미입금자 재요청에서 전원 완료까지')}
      <div class="flow-groups">${sf.slice(part * 2, part * 2 + 2).map((g, i) => `<div class="fg" style="--n:${g.frames.length}"><h4>${esc(g.title)}</h4><p class="fg-desc">${esc(cs.solutionSteps[part * 2 + i][1])}</p><div class="fg-frames">${g.frames.map(([rel, cap]) => `<figure class="phone sm">${img(rel, cap)}<figcaption>${esc(cap)}</figcaption></figure>`).join('')}</div></div>`).join('')}</div>`);
  }
  contentPage(k, '선택 이유와 검증 계획', `
    <div class="split s-6-6">
      <div>${headline(cs.rationale.label, cs.rationale.title)}${compareTable(cs.rationale.rows.map((r, i) => [r[0], r[1], i === 1]))}<p class="note">${esc(cs.rationale.note)}</p>${proposals(cs.proposals.items.slice(0, 3), '1차 초안에서 고친 부분')}</div>
      <div>${label(cs.testFlow.label)}<h3>${esc(cs.testFlow.title)}</h3><p class="small">${esc(cs.testFlow.intro)}</p>${steps(cs.testFlow.steps, 'vertical')}</div>
    </div>`);
}

// --- 공통 UI 기준 ---
startPage.designsystem = pages.length + 1;
{
  const k = 'designsystem', cs = C[k];
  opener(k, `<img class="op-wide" src="${asset(cs.heroVisual[0])}" alt="${esc(cs.heroVisual[1])}">`);
  problemPage(k, { flow: cs.storyFlow, context: true });
  const st = cs.inputStates;
  contentPage(k, '상태 규칙', `
    <div class="split s-6-6">
      <div>${headline(cs.rationale.label, cs.rationale.title)}${compareTable(cs.rationale.rows)}
        <div class="mt">${factRows(st.reuse)}</div>
      </div>
      <div>${label(st.label)}<h3>${esc(st.title)}</h3><p class="small">${esc(st.intro)}</p>
        <div class="field-states">${st.states.map(([n, v, c, d]) => `<div class="fs"><span class="fs-name">${esc(n)}</span><div class="fs-box ${c}">${esc(v)}</div><p>${esc(d)}</p></div>`).join('')}</div>
      </div>
    </div>`);
  const ex = cs.extensionFlow;
  const ai = cs.evidenceSlots.find((s) => s.id === 'ai-evidence');
  const tokens = cs.evidenceSlots.find((s) => s.id === 'tokens');
  contentPage(k, '토큰과 AI로 확장', `
    ${headline(ex.label, ex.title, ex.intro)}
    ${steps(ex.steps)}
    <div class="grid2 extension-evidence">${figure(tokens.slots[2][2], tokens.slots[2][0] + ' · ' + tokens.slots[2][1])}${figure(ai.slots[0][2], ai.slots[0][0] + ' · ' + ai.slots[0][1])}</div>`);
  contentPage(k, '확장 결과와 직접 고친 부분', `
    ${headline('확장 결과와 검수', 'AI가 만든 화면도, 기준에 맞게 직접 고쳤습니다.')}
    <div class="grid2 evidence">${figure(ai.slots[1][2], ai.slots[1][0] + ' · ' + ai.slots[1][1], 'shadow')}${figure(ai.slots[2][2], ai.slots[2][0] + ' · ' + ai.slots[2][1], 'shadow')}</div>`);
}

// ===== 그 밖의 작업 =====
startPage.more = pages.length + 1;
for (const k of MORE) {
  const p = P[k], cs = C[k] || {};
  const hero = cs.heroVisual || cs.finalVisual;
  const portrait = hero[3] === 'portrait';
  const second = (cs.visuals || []).find((v) => v[0] !== hero[0]);
  const visual = portrait
    ? `<div class="more-vis portrait">${phones([[hero[0], hero[1]]], 'single')}${second ? figure(second[0], second[1], 'shadow') : ''}</div>`
    : `<div class="more-vis">${figure(hero[0], hero[1], 'shadow')}</div>`;
  page(`
    <div class="split s-5-7">
      <div class="more-text">
        <div class="more-kicker">그 밖의 작업</div>
        <h2>${esc(SHORT[k])}</h2>
        <p class="lede">${esc(p.summary)}</p>
        ${notice(k)}
        <dl class="op-meta compact"><div><dt>기간</dt><dd>${esc(p.period)}</dd></div><div><dt>역할</dt><dd>${esc(p.role)}</dd></div></dl>
        <div class="callout">${label('해결할 문제')}<p>${esc(p.problem)}</p></div>
        ${factRows(p.outcomes)}
      </div>
      ${visual}
    </div>`, { key: k, label: `그 밖의 작업 · ${SHORT[k]}`, style: pstyle(p), id: `project-${k}` });
}

// ===== 기타 작업: 채용 공고 =====
startPage.other = pages.length + 1;
page(`
  <div class="split s-4-8">
    <div class="more-text">
      <div class="more-kicker">기타 작업</div>
      <h2>신입사원 공개채용 공고</h2>
      <p class="lede">UX 프로젝트 외에 맡은 사내 시각 디자인 작업입니다.</p>
      ${factRows([['구성 순서', '회사 소개 → 모집 분야 → 공통사항 → 지원 방법 → 채용 절차'], ['정보 정리', '20여 개 모집 분야를 표 하나로 정리']])}
      <p class="note">세로로 긴 원본을 두 부분으로 나눠 보여드립니다.</p>
    </div>
    <div class="poster-slices">${[0, 1].map((i) => `<div class="slice"><img src="${asset('assets/other/recruit-poster.jpg')}" alt="채용 공고 ${i + 1}/2" style="--i:${i}"></div>`).join('')}</div>
  </div>`, { label: '기타 작업 · 채용 공고', id: 'other' });

// ===== 마지막: 연락처 =====
page(`
  <div class="cv-top"><a class="wordmark" href="#cover">HANUL<span></span></a><a href="#contents">프로젝트 목차 ↗</a></div>
  <div class="end">
    <h2>함께 만들 서비스에 대해<br>이야기 나누고 싶습니다.</h2>
    <p>UX/UI 디자이너 · 모바일 앱·서비스 UI · 웹 퍼블리싱</p>
    <a class="contact-cta" href="mailto:hanul.designer@gmail.com">메일 보내기 <span>↗</span></a>
  </div>
  ${contacts()}`, { cls: 'cover bare closing', id: 'contact', label: '연락처' });

// ===== 소개 페이지 채우기 =====
{
  pages[introIndex].body = `
  <div class="split s-6-6 about-grid">
    <div class="intro-copy">
      ${label('소개')}
      <h2 class="intro-h">웹디자인에서<br>매일 쓰는 서비스 설계로.</h2>
      <p class="lede">2020년 9월부터 6년간 UX/UI 디자인과 퍼블리싱 실무를 해왔습니다. 웹디자인과 퍼블리싱으로 시작해, 사용자가 매일 반복하는 기록·조회 흐름을 설계하는 일로 범위를 넓혔습니다.</p>
      <p class="body">개발자와 iOS 앱을 공동 기획해 출시했고, 업무 서비스에서는 사용 중 드러난 요구를 받아 디자인부터 AI 활용 퍼블리싱까지 직접 화면을 확장했습니다. 기준 문서와 토큰을 만들어 혼자서도 화면을 일관되게 확장하는 방식으로 일합니다.</p>
      <div class="expertise">${[
        ['흐름을 정리합니다', '매일 반복하는 기록·조회에서 사용자가 다음에 해야 할 일을 먼저 보이게 합니다.'],
        ['화면으로 구체화합니다', '모바일 앱부터 업무 대시보드까지 정보 위계와 입력 상태를 설계합니다.'],
        ['구현까지 연결합니다', 'HTML·CSS·SCSS 퍼블리싱, 디자인 토큰과 기준 문서로 화면을 확장합니다.'],
      ].map(([a,b]) => `<div><h4>${a}</h4><p>${b}</p></div>`).join('')}</div>
    </div>
    <div class="intro-career">
      ${label('경력')}
      <div class="career">
        <div><span class="when">2022.12 — 2026.12 퇴사 예정</span><h4>삼안 기술개발센터 디자인팀 · 연구원/팀원</h4><p>B2B 플랫폼·ERP·모바일 업무 서비스 · 공통 UI 기준 · HTML·CSS·SCSS 퍼블리싱</p></div>
        <div><span class="when">2020.09 — 2022.12</span><h4>핸섬피쉬 디자인2팀 · 대리</h4><p>기업 웹사이트 약 20개 · 반응형 UI 디자인 · 퍼블리싱</p></div>
      </div>
      <div class="skills">${['정보 구조 / 사용자 흐름', 'UI Design', 'Figma', '프로토타이핑(Figma·Protopie)', '사용성 테스트', 'HTML·CSS·SCSS', '디자인 토큰', 'AI 활용 퍼블리싱'].map((s) => `<span>${s}</span>`).join('')}</div>
      <a class="text-link" href="#contents">프로젝트에서 작업 방식 보기 ↗</a>
    </div>
  </div>`;

  const thumbs = { tbm: 'assets/cases/public-concepts/tbm-home.svg', pet: C.pet.finalVisual[0], dashboard: C.dashboard.heroVisual[0], settle: C.settle.screenFlow.groups[0].frames[0][0], designsystem: C.designsystem.heroVisual[0] };
  pages[contentsIndex].body = `
    <div class="contents-heading"><h2>선택한 프로젝트</h2><p>프로젝트를 누르면 해당 페이지로 이동합니다.</p></div>
    <div class="contents-grid"><ol class="toc-list">${FEATURED.map(k => `<li><a href="#project-${k}"><span class="toc-no">${esc(P[k].no)}</span><div class="toc-thumb">${img(thumbs[k], SHORT[k])}</div><div><h3>${esc(SHORT[k])}</h3><p>${esc(P[k].summary)}</p></div><span class="toc-pg">${String(startPage[k]).padStart(2, '0')} <i>↗</i></span></a></li>`).join('')}</ol>
    <aside class="toc-archive">${label('그 밖의 작업')}${MORE.map((k,i) => `<a href="#project-${k}"><h4>${esc(SHORT[k])}</h4><span>${String(startPage.more + i).padStart(2,'0')} ↗</span></a>`).join('')}
    <a class="toc-other" href="#other"><h4>신입사원 공개채용 공고</h4><span>${String(startPage.other).padStart(2,'0')} ↗</span></a>
    <p>각 사례의 하단 링크에서 웹 상세를 볼 수 있습니다.</p></aside></div>`;
}

// ---------- CSS ----------
const css = fs.readFileSync(path.join(__dirname, 'portfolio-pdf.css'), 'utf8');

const total = pages.length;
const html = `<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<title>이한울 포트폴리오</title>
<meta name="author" content="이한울">
<style>${css}</style>
</head>
<body>
${pages.map((pg, i) => frame(pg, i + 1, total)).join('\n')}
</body>
</html>`;

fs.mkdirSync(OUT_DIR, { recursive: true });
fs.writeFileSync(HTML_PATH, html);
fs.writeFileSync(path.join(OUT_DIR, 'navigation.json'), JSON.stringify(pages.map((pg,i) => ({page: i+1,id: pg.id,label:pg.label})), null, 2));
console.log(`HTML: ${path.relative(ROOT, HTML_PATH)} (${total}쪽)`);

// CSS local() 폰트에 의존하지 않고, 파일을 직접 로드해 굵기별 실제 Pretendard를 사용한다.
const fontDir = process.env.PRETENDARD_DIR || path.join(os.homedir(), 'Library', 'Fonts');
fs.mkdirSync(path.join(OUT_DIR, 'fonts'), { recursive: true });
for (const weight of ['Regular', 'Medium', 'SemiBold', 'Bold', 'ExtraBold']) {
  const file = `Pretendard-${weight}.otf`;
  const source = path.join(fontDir, file);
  if (!fs.existsSync(source)) throw new Error(`Pretendard 없음: ${source}. PRETENDARD_DIR로 설치 경로를 지정하세요.`);
  fs.copyFileSync(source, path.join(OUT_DIR, 'fonts', file));
}

if (process.argv.includes('--html-only')) process.exit(0);

async function render() {
  const browser = await chromium.launch({ executablePath: CHROME, headless: true });
  try {
    const tab = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
    // 생성 HTML은 자체 스크립트가 없으며 외부 자원도 요청하지 않는다.
    await tab.route(/^https?:/, route => route.abort());
    await tab.goto(pathToFileURL(HTML_PATH).href);
    await tab.emulateMedia({ media: 'print' });
    await tab.evaluate(async () => {
      await document.fonts.ready;
      await Promise.all([...document.images].map(i => i.decode()));
      const fonts = [...document.fonts];
      if (fonts.length !== 5 || fonts.some(f => f.status !== 'loaded')) throw Error('Pretendard 글꼴 로드 실패');
    });
    const problems = await tab.evaluate(() => [...document.querySelectorAll('.pg-body')].flatMap(body => {
      const box = body.getBoundingClientRect();
      const bottom = box.bottom - parseFloat(getComputedStyle(body).paddingBottom);
      return [...body.querySelectorAll('h1,h2,h3,h4,p,dd,dt,figcaption,img,a')].filter(el => {
        const b = el.getBoundingClientRect();
        // 의도적으로 잘라 보여주는 포스터만 제외한다.
        return !el.closest('.slice') && (b.bottom > bottom + 2 || b.right > box.right + 2 || b.left < box.left - 2);
      }).map(el => ({page: body.closest('.page').id, text: (el.textContent || el.getAttribute('alt') || '').slice(0,80)}));
    }));
    fs.writeFileSync(path.join(OUT_DIR, 'layout-report.json'), JSON.stringify(problems, null, 2));
    if (problems.length) throw Error(`PDF 레이아웃 넘침 ${problems.length}건: layout-report.json 확인`);
    const dest = path.join(OUT_DIR, PDF_NAME);
    const raw = path.join(OUT_DIR, 'portfolio.raw.pdf');
    await tab.pdf({ path: raw, preferCSSPageSize: true, printBackground: true, tagged: true });
    execFileSync('swift', ['-module-cache-path', path.join(os.tmpdir(), 'portfolio-swift-cache'),
      path.join(__dirname, 'finalize-portfolio-pdf.swift'), raw, path.join(OUT_DIR, 'navigation.json'), dest], { stdio: 'inherit' });
    fs.rmSync(raw);
    console.log(`PDF: ${path.relative(ROOT, dest)} (${(fs.statSync(dest).size / 1024 / 1024).toFixed(1)}MB)`);
  } finally { await browser.close(); }
}
render().catch(error => { console.error(error); process.exitCode = 1; });
