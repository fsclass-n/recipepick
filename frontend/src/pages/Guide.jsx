import { useState } from "react";
import { Link } from "react-router";
import { useAuth } from "../context/AuthContext";

const VIDEO_BASE = "https://fsclass-n.github.io/recipepick/assets";

const QUICK_STEPS = [
  {
    image: "/images/guide/login.webp",
    alt: "로그인 화면 — 테스트 회원 체험 패널과 로그인 유형 3종 탭",
    title: "체험 계정으로 로그인",
    body: "회원가입 없이 바로 체험할 수 있습니다. 로그인 페이지의 '테스트 회원으로 체험하기'를 클릭하면 당뇨 관리 회원 계정으로 바로 로그인됩니다.",
    points: ["클릭 한 번으로 자동 입력 · 바로 로그인", "Google · Naver · Kakao 소셜 로그인도 지원", "테스트 관리자 계정으로 백오피스도 둘러볼 수 있습니다"],
  },
  {
    image: "/images/guide/fridge.webp",
    alt: "냉장고 파먹기 화면 — 재료 카드와 할인 매칭 하이라이트",
    title: "냉장고를 채워 주세요",
    body: "냉장고 속 재료를 등록하면 유통기한 임박 순으로 정리됩니다. '사진으로 등록'을 눌러 냉장고 사진을 올리면 Gemini가 재료와 수량을 알아서 인식합니다.",
    points: ["사진 한 장으로 재료·수량 자동 인식(Gemini vision)", "유통기한 임박 재료는 D-day 표시로 먼저 보여요", "할인 중인 재료는 주황색 테두리로 자동 하이라이트"],
  },
  {
    image: "/images/guide/deals.webp",
    alt: "마감세일 화면 — 마트별 요약 카드와 할인 상품 목록",
    title: "마감세일을 둘러보세요",
    body: "RPA가 이마트·롯데마트·홈플러스·오아시스마켓의 할인 식재료를 매시간 수집합니다. 마트별 평균 할인율과 절약 금액을 비교하고 장바구니에 담아 보세요.",
    points: ["4개 마트 할인을 한 화면에서 비교", "마감세일만 보기 · 할인율순 정렬 · 재료 검색", "담은 재료는 냉장고로 바로 옮길 수 있습니다"],
  },
  {
    image: "/images/guide/recipe.webp",
    alt: "AI 레시피 화면 — 셰프 스타일 선택과 건강 관리 목표",
    title: "AI 레시피를 생성하세요",
    body: "냉장고 재료와 마트 할인 식재료, 내 건강 상태를 조합해 Gemini가 새로운 레시피를 만들어 줍니다. 셰프 스타일을 고르면 그 스타일의 조리법으로 창작합니다.",
    points: ["백종원·안성재·이연복·최현석·심영순 셰프 스타일 5종", "당뇨·다이어트·고혈압 등 건강 타입별 영양 기준 비교", "건강 기준에 맞지 않으면 스타일보다 건강을 우선합니다"],
  },
];

const PIPELINE = [
  { icon: "fa-robot", label: "RPA 수집", desc: "4개 마트 할인 크롤링" },
  { icon: "fa-link", label: "매칭", desc: "냉장고 ↔ 할인 재료" },
  { icon: "fa-wand-magic-sparkles", label: "AI 창작", desc: "Gemini 맞춤 레시피" },
  { icon: "fa-bell", label: "실시간 알림", desc: "WebSocket 푸시" },
  { icon: "fa-utensils", label: "오늘의 요리", desc: "건강 한 끼 완성" },
];

const TECH_HIGHLIGHTS = [
  {
    icon: "fa-robot",
    title: "실제 브라우저 RPA 수집",
    body: "Playwright가 실제 Chromium으로 마트 페이지를 렌더링해 할인 상품을 수집합니다. robots.txt를 존중해 수집이 제한된 마트는 DEMO 데이터로 표시를 붙여 제공합니다.",
  },
  {
    icon: "fa-brain",
    title: "Gemini AI, 읽기와 창작",
    body: "냉장고 사진에서는 vision 모델이 재료·수량을 인식하고, 레시피는 구조화 출력(JSON 스키마)으로 받아 영양·단계가 일관되게 나옵니다. 실패 시 규칙 기반 템플릿으로 안전하게 대체됩니다.",
  },
  {
    icon: "fa-bolt",
    title: "WebSocket 실시간 알림",
    body: "새 마감세일이 매칭되면 페이지를 새로고침하지 않아도 벨 아이콘으로 즉시 알림이 옵니다. 텔레그램·디스코드·이메일 웹훅으로도 받을 수 있습니다.",
  },
  {
    icon: "fa-user-shield",
    title: "로그인 3유형 권한 모델",
    body: "일반 회원 · 테스트 관리자(열람 전용) · 실제 관리자(키 인증)를 JWT 클레임으로 구분합니다. 시연용 계정은 서버가 모든 변경을 차단해 데이터가 오염되지 않습니다.",
  },
  {
    icon: "fa-server",
    title: "EC2 + RDS/TiDB 자동 전환",
    body: "주력 인프라는 AWS EC2 + RDS입니다. RDS가 멈추면 TiDB Cloud로 자동 전환되고, RDS가 복구되면 포트 감지로 자동 복귀합니다 — 시연 중에도 서비스가 끊기지 않습니다.",
  },
  {
    icon: "fa-rocket",
    title: "GitHub Actions CI/CD",
    body: "main 푸시 한 번에 테스트 26개 → 프런트 빌드 → Docker 빌드 → EC2 SSH 배포까지 자동입니다. Render·Netlify 백업 사이트도 같은 커밋으로 동시에 배포됩니다.",
  },
];

const FAQS = [
  {
    q: "설치 없이 바로 써볼 수 있나요?",
    a: "네, 웹 서비스입니다. 로그인 페이지에서 '테스트 회원으로 체험하기'를 클릭 한 번 하면 모든 기능을 바로 체험할 수 있습니다. 테스트 관리자 계정으로 관리자 화면도 둘러볼 수 있습니다.",
  },
  {
    q: "제 개인 정보를 입력해도 되나요?",
    a: "공개 테스트 계정에는 개인 정보를 입력하지 마세요. 같은 계정을 다른 사람도 볼 수 있습니다. 직접 회원가입하면 본인만 볼 수 있는 냉장고와 장바구니가 생기고, 냉장고 사진은 서버에 저장되지 않고 인식 후 바로 버려집니다.",
  },
  {
    q: "마트 할인 정보는 진짜인가요?",
    a: "홈플러스와 오아시스마켓은 실제 페이지에서 수집한 라이브 데이터입니다. 이마트·롯데마트는 수집이 제한돼 DEMO 표시를 붙인 시뮬레이션 데이터로 제공하며, 카드에 DEMO 배지가 붙습니다. 실제 매장 가격과는 다를 수 있으니 방문 전 확인해 보세요.",
  },
  {
    q: "AI 레시피가 가끔 템플릿으로 나오는 이유는?",
    a: "Gemini 무료 할당량이 소진되거나 일시 오류가 나면 규칙 기반 템플릿 레시피로 대체되고, 화면에 그 사유가 표시됩니다. 잠시 후 다시 시도하면 AI 레시피가 생성됩니다.",
  },
  {
    q: "영양 정보는 정확한가요?",
    a: "AI가 추정한 참고용 값입니다. 의학적 진단·처방을 대체하지 않으므로, 당뇨·고혈압 등 질환 관리는 전문가 상담을 우선해 주세요. 정확한 영양 데이터 연동은 고도화 과제로 남겨 두었습니다.",
  },
  {
    q: "이 프로젝트의 코드를 볼 수 있나요?",
    a: "GitHub에 전체 소스가 공개되어 있습니다. 프런트엔드·백엔드·RPA 크롤러·CI/CD 파이프라인·배포 문서까지 모두 포함되어 있으며, 푸시부터 EC2 배포까지의 Actions 로그도 확인할 수 있습니다.",
  },
];

function VideoSection() {
  const [playing, setPlaying] = useState(false);
  return (
    <section id="video" className="scroll-mt-24">
      <div className="card overflow-hidden p-0">
        {playing ? (
          <video className="aspect-video w-full bg-ink" src={`${VIDEO_BASE}/video/recipepick_highlight_3min.mp4`} controls autoPlay playsInline />
        ) : (
          <button type="button" onClick={() => setPlaying(true)} className="group relative block aspect-video w-full" aria-label="데모 영상 재생">
            <img src={`${VIDEO_BASE}/img/thumb-highlight.jpg`} alt="RecipePick 데모 영상 미리보기" className="size-full object-cover" loading="lazy" />
            <span className="absolute inset-0 flex items-center justify-center bg-ink/30 transition group-hover:bg-ink/40">
              <span className="grid size-20 place-items-center rounded-full bg-tomato-500 text-2xl text-white shadow-2xl transition group-hover:scale-110">
                <i className="fa-solid fa-play ml-1" />
              </span>
            </span>
          </button>
        )}
      </div>
      <p className="mt-3 text-center text-xs text-stone-500">
        3분 하이라이트 영상 — 로그인부터 AI 레시피 생성까지 실제 동작을 녹화했습니다. 재생 버튼을 누를 때만 영상을 받아오므로 데이터를 아낄 수 있습니다.
      </p>
    </section>
  );
}

function StepCard({ step, index }) {
  const even = index % 2 === 0;
  return (
    <div className={`flex flex-col gap-6 lg:items-center lg:gap-10 ${even ? "lg:flex-row" : "lg:flex-row-reverse"}`}>
      <div className="lg:w-1/2">
        <div className="card overflow-hidden p-0 shadow-lg shadow-stone-900/5">
          <img src={step.image} alt={step.alt} className="w-full" loading="lazy" />
        </div>
      </div>
      <div className="lg:w-1/2">
        <div className="flex items-center gap-3">
          <span className="serif-en grid size-10 shrink-0 place-items-center rounded-full bg-tomato-500 text-lg font-bold text-white">{index + 1}</span>
          <h3 className="text-xl font-bold text-leaf-950 dark:text-stone-100">{step.title}</h3>
        </div>
        <p className="mt-4 text-[15px] leading-relaxed text-stone-600 dark:text-stone-300">{step.body}</p>
        <ul className="mt-4 space-y-2">
          {step.points.map((point) => (
            <li key={point} className="flex items-start gap-2 text-sm text-stone-600 dark:text-stone-300">
              <i className="fa-solid fa-circle-check mt-0.5 shrink-0 text-leaf-600 dark:text-leaf-400" />
              {point}
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}

function Faq() {
  const [open, setOpen] = useState(0);
  return (
    <div className="divide-y divide-stone-200 border-y border-stone-200 dark:divide-ink-line dark:border-ink-line">
      {FAQS.map((faq, i) => (
        <div key={faq.q}>
          <button onClick={() => setOpen(open === i ? -1 : i)} className="flex w-full items-center justify-between gap-6 py-6 text-left" aria-expanded={open === i}>
            <span className="flex gap-4 text-[16px] font-semibold">
              <span className="serif-en text-tomato-500">Q{String(i + 1).padStart(2, "0")}</span>{faq.q}
            </span>
            <span className={`grid size-8 shrink-0 place-items-center rounded-full border border-stone-300 transition dark:border-ink-line ${open === i ? "rotate-45 border-leaf-800 bg-leaf-800 text-white" : ""}`}>
              <i className="fa-solid fa-plus text-xs" />
            </span>
          </button>
          <div className={`grid transition-all duration-300 ${open === i ? "grid-rows-[1fr]" : "grid-rows-[0fr]"}`}>
            <p className="overflow-hidden pl-12 text-[15px] leading-relaxed text-stone-600 dark:text-stone-300"><span className="block pb-6">{faq.a}</span></p>
          </div>
        </div>
      ))}
    </div>
  );
}

export default function Guide() {
  const { user } = useAuth();
  const startTo = user ? "/dashboard" : "/login";
  return (
    <div className="container-x space-y-24 py-10 sm:py-14">
      {/* 히어로 */}
      <section className="text-center">
        <p className="eyebrow"><i className="fa-solid fa-graduation-cap" />활용 가이드</p>
        <h1 className="mt-4 text-4xl leading-tight text-leaf-950 sm:text-5xl dark:text-stone-50">처음이어도, 3분이면 충분합니다</h1>
        <p className="mx-auto mt-5 max-w-2xl text-[15px] leading-relaxed text-stone-600 dark:text-stone-300">
          RecipePick은 마감세일 식재료와 냉장고 속 임박 재료를 AI가 내 건강에 맞는 한 끼로 큐레이션하는 레스큐 키친입니다.
          설치 없이 체험 계정 하나로 모든 기능을 사용해 볼 수 있습니다.
        </p>
        <div className="mt-8 flex flex-wrap items-center justify-center gap-3">
          <Link to={startTo} className="btn-primary"><i className="fa-solid fa-bolt" />지금 바로 체험하기</Link>
          <a href="#video" className="btn-ghost"><i className="fa-solid fa-play" />데모 영상 보기</a>
        </div>
        <nav className="mt-8 flex flex-wrap items-center justify-center gap-2" aria-label="가이드 목차">
          {[
            ["#video", "데모 영상"],
            ["#quickstart", "3분 빠른 시작"],
            ["#how-it-works", "작동 원리"],
            ["#engineering", "기술 하이라이트"],
            ["#faq", "FAQ"],
          ].map(([href, label]) => (
            <a key={href} href={href} className="rounded-full border border-stone-300 bg-white px-4 py-1.5 text-sm font-medium text-stone-600 transition hover:border-leaf-700 hover:text-leaf-900 dark:border-ink-line dark:bg-ink-soft dark:text-stone-300 dark:hover:text-white">
              {label}
            </a>
          ))}
        </nav>
      </section>

      <VideoSection />

      {/* 3분 빠른 시작 */}
      <section id="quickstart" className="scroll-mt-24">
        <div className="mb-12 text-center">
          <p className="eyebrow">Quick Start</p>
          <h2 className="mt-2 text-3xl text-leaf-950 sm:text-4xl dark:text-stone-50">3분 빠른 시작</h2>
          <p className="mx-auto mt-3 max-w-xl text-sm text-stone-500 dark:text-stone-400">마감세일 식재료가 건강한 한 끼가 되기까지, 네 단계면 끝납니다.</p>
        </div>
        <div className="space-y-16">
          {QUICK_STEPS.map((step, i) => (
            <StepCard key={step.title} step={step} index={i} />
          ))}
        </div>
      </section>

      {/* 작동 원리 */}
      <section id="how-it-works" className="scroll-mt-24">
        <div className="rounded-[2rem] bg-leaf-950 p-8 text-white sm:p-12 dark:bg-ink-deep">
          <div className="mb-10 text-center">
            <p className="eyebrow !text-tomato-300">How It Works</p>
            <h2 className="mt-2 text-3xl sm:text-4xl">마트 할인에서 식탁까지, 다섯 단계 파이프라인</h2>
          </div>
          <ol className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
            {PIPELINE.map((step, i) => (
              <li key={step.label} className="relative rounded-2xl bg-white/5 p-5 text-center">
                <span className="serif-en absolute top-3 left-3 text-xs font-bold text-tomato-400">{String(i + 1).padStart(2, "0")}</span>
                <span className="mx-auto grid size-12 place-items-center rounded-xl bg-tomato-500/15 text-xl text-tomato-300">
                  <i className={`fa-solid ${step.icon}`} />
                </span>
                <p className="mt-3 font-semibold">{step.label}</p>
                <p className="mt-1 text-xs text-white/60">{step.desc}</p>
              </li>
            ))}
          </ol>
          <p className="mt-8 text-center text-sm leading-relaxed text-white/70">
            찾는 수고는 RPA가, 고민은 AI가 대신합니다 — <strong className="text-tomato-300">사람은 맛있게 먹기만 하면 됩니다.</strong>
            {" "}수집부터 알림까지 전 과정이 자동으로 이어지는 것이 RecipePick의 핵심 설계입니다.
          </p>
        </div>
      </section>

      {/* 기술 하이라이트 */}
      <section id="engineering" className="scroll-mt-24">
        <div className="mb-10 text-center">
          <p className="eyebrow">Engineering</p>
          <h2 className="mt-2 text-3xl text-leaf-950 sm:text-4xl dark:text-stone-50">기술 하이라이트</h2>
          <p className="mx-auto mt-3 max-w-xl text-sm text-stone-500 dark:text-stone-400">
            이 서비스는 프로토타입이 아니라 실제 배포 파이프라인 위에서 동작합니다. 화면 뒤에서 일어나는 일들입니다.
          </p>
        </div>
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {TECH_HIGHLIGHTS.map((item) => (
            <div key={item.title} className="card p-6">
              <span className="grid size-11 place-items-center rounded-xl bg-leaf-100 text-lg text-leaf-700 dark:bg-leaf-900/40 dark:text-leaf-300">
                <i className={`fa-solid ${item.icon}`} />
              </span>
              <h3 className="mt-4 font-bold text-leaf-950 dark:text-stone-100">{item.title}</h3>
              <p className="mt-2 text-sm leading-relaxed text-stone-600 dark:text-stone-300">{item.body}</p>
            </div>
          ))}
        </div>
        <div className="card mt-6 flex flex-col items-center gap-4 border-honey-400/40 bg-honey-200/30 p-6 text-center sm:flex-row sm:text-left dark:border-honey-300/20 dark:bg-ink-soft">
          <span className="grid size-12 shrink-0 place-items-center rounded-xl bg-ink text-xl text-honey-300 dark:bg-ink-deep">
            <i className="fa-brands fa-github" />
          </span>
          <div className="flex-1">
            <h3 className="font-bold text-leaf-950 dark:text-stone-100">전체 소스 코드와 배포 로그가 공개되어 있습니다</h3>
            <p className="mt-1 text-sm text-stone-600 dark:text-stone-300">
              저장소의 README와 docs/에 배포 가이드·진행일지·트러블슈팅 경험까지 문서화되어 있습니다.
            </p>
          </div>
          <a href="https://github.com/fsclass-n/recipepick" target="_blank" rel="noreferrer" className="btn-primary shrink-0">
            GitHub 저장소 <i className="fa-solid fa-arrow-right" />
          </a>
        </div>
      </section>

      {/* 주의사항 + FAQ */}
      <section id="faq" className="scroll-mt-24">
        <div className="mb-8 text-center">
          <p className="eyebrow">FAQ</p>
          <h2 className="mt-2 text-3xl text-leaf-950 sm:text-4xl dark:text-stone-50">자주 묻는 질문</h2>
        </div>
        <div className="card mb-8 flex items-start gap-3 border-amber-200 bg-amber-50 p-5 dark:border-amber-800/40 dark:bg-amber-950/30">
          <i className="fa-solid fa-triangle-exclamation mt-0.5 shrink-0 text-amber-600" />
          <div className="text-sm leading-relaxed text-amber-900 dark:text-amber-200">
            <strong className="font-semibold">시연 서비스 이용 안내</strong> — 공개 테스트 계정은 여러 사람이 함께 사용합니다.
            개인 정보는 입력하지 말아 주세요. 백업 사이트(Render)는 무료 티어라 첫 접속이 1분 정도 걸릴 수 있으며,
            주력 사이트(recipepick.duckdns.org)는 항상 켜져 있습니다.
          </div>
        </div>
        <Faq />
      </section>

      {/* 마무리 CTA */}
      <section className="rounded-[2rem] bg-leaf-950 p-10 text-center text-white sm:p-14 dark:bg-ink-deep">
        <i className="fa-solid fa-seedling text-3xl text-tomato-400" />
        <h2 className="mt-4 text-3xl sm:text-4xl">이제 직접 해볼 차례입니다</h2>
        <p className="mx-auto mt-3 max-w-lg text-sm leading-relaxed text-white/70">
          체험 계정으로 로그인하고 냉장고 사진을 올려 보세요. 3분이면 마감세일 재료가 내 건강에 맞는 한 끼로 바뀌는 것을 확인할 수 있습니다.
        </p>
        <div className="mt-7 flex flex-wrap items-center justify-center gap-3">
          <Link to={startTo} className="btn-primary"><i className="fa-solid fa-bolt" />체험 시작하기</Link>
          <Link to="/deals" className="btn-ghost border-white/20 bg-white/10 text-white hover:bg-white/20 dark:border-white/20">
            마감세일로 바로 가기
          </Link>
        </div>
      </section>
    </div>
  );
}
