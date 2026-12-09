import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowRight, CalendarCheck, Camera, Scissors, ShieldCheck, Sparkles } from "lucide-react";

const steps = [
  {
    num: "01",
    icon: Camera,
    title: "1. AI Face Analysis",
    desc: "Upload a front-facing photo. MediaPipe & OpenCV measure facial geometry to classify your face shape and hair texture.",
  },
  {
    num: "02",
    icon: Sparkles,
    title: "2. Bespoke Hairstyles",
    desc: "Receive ranked hairstyle recommendations with confidence scores, explanations, and virtual before-and-after previews.",
  },
  {
    num: "03",
    icon: Scissors,
    title: "3. Services & Master Barbers",
    desc: "Choose grooming services with transparent INR pricing, select your preferred barber, and pick an available slot.",
  },
  {
    num: "04",
    icon: CalendarCheck,
    title: "4. Instant Razorpay Checkout",
    desc: "Complete secure UPI, card, or net banking payments with verified confirmation and digital receipts.",
  },
];

const diagnosticTiles = [
  ["Oval & Round", "Crown elevation & structured taper"],
  ["Square & Diamond", "Softened angles & temple balance"],
  ["Heart & Oblong", "Forehead fringe & side proportion"],
  ["Virtual Preview", "Before & after slider in seconds"],
];

const marqueeItems = [
  "468-LANDMARK AI SCAN",
  "6 FACE SHAPES CLASSIFIED",
  "VIRTUAL BEFORE & AFTER TRY-ON",
  "MASTER STUDIO BARBERS",
  "TRANSPARENT INR PRICING",
  "INSTANT RAZORPAY CHECKOUT",
];

export default function HomePage() {
  const workflowRef = useRef(null);
  const ctaRef = useRef(null);
  const [workflowVisible, setWorkflowVisible] = useState(false);
  const [ctaVisible, setCtaVisible] = useState(false);
  const [pointer, setPointer] = useState({ x: 50, y: 40, tiltX: 0, tiltY: 0 });

  useEffect(() => {
    if (typeof IntersectionObserver === "undefined") {
      setWorkflowVisible(true);
      setCtaVisible(true);
      return undefined;
    }

    const observeOnce = (node, setter) => {
      if (!node) return null;
      const obs = new IntersectionObserver(
        (entries) => {
          if (entries.some((entry) => entry.isIntersecting)) {
            setter(true);
            obs.disconnect();
          }
        },
        { threshold: 0.14 }
      );
      obs.observe(node);
      return obs;
    };

    const obs1 = observeOnce(workflowRef.current, setWorkflowVisible);
    const obs2 = observeOnce(ctaRef.current, setCtaVisible);

    return () => {
      obs1?.disconnect();
      obs2?.disconnect();
    };
  }, []);

  const handleHeroMouseMove = (e) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const xPct = ((e.clientX - rect.left) / rect.width) * 100;
    const yPct = ((e.clientY - rect.top) / rect.height) * 100;
    const tiltY = ((xPct - 50) / 50) * 4;
    const tiltX = ((50 - yPct) / 50) * 4;
    setPointer({ x: xPct, y: yPct, tiltX, tiltY });
  };

  const resetHeroMouse = () => {
    setPointer({ x: 50, y: 40, tiltX: 0, tiltY: 0 });
  };

  return (
    <div>
      {/* Cinematic Hero */}
      <section
        onMouseMove={handleHeroMouseMove}
        onMouseLeave={resetHeroMouse}
        className="relative overflow-hidden bg-obsidian text-white"
      >
        {/* Interactive Mouse Spotlight */}
        <div
          aria-hidden="true"
          className="pointer-events-none absolute inset-0 transition-opacity duration-500"
          style={{
            background: `radial-gradient(620px circle at ${pointer.x}% ${pointer.y}%, rgba(212, 175, 55, 0.16), transparent 60%)`,
          }}
        />

        {/* Volumetric Studio Light Beams */}
        <div
          aria-hidden="true"
          className="cinema-beam pointer-events-none absolute -top-36 right-1/4 h-[520px] w-72 bg-gradient-to-b from-gold/20 via-gold/5 to-transparent blur-3xl"
        />
        <div
          aria-hidden="true"
          className="ambient-orb pointer-events-none absolute -right-24 -top-24 h-96 w-96 rounded-full bg-gold/20 blur-3xl"
        />
        <div
          aria-hidden="true"
          className="ambient-orb-reverse pointer-events-none absolute -bottom-28 -left-24 h-80 w-80 rounded-full bg-gold/10 blur-3xl"
        />

        {/* Architectural Grid + Cinema Vignette */}
        <div
          aria-hidden="true"
          className="pointer-events-none absolute inset-0 bg-[linear-gradient(to_right,rgba(212,175,55,0.05)_1px,transparent_1px),linear-gradient(to_bottom,rgba(212,175,55,0.05)_1px,transparent_1px)] bg-[size:48px_48px] [mask-image:radial-gradient(ellipse_at_center,black_35%,transparent_80%)]"
        />
        <div
          aria-hidden="true"
          className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_center,transparent_50%,rgba(0,0,0,0.65)_100%)]"
        />

        <div className="relative mx-auto grid max-w-7xl gap-12 px-4 py-20 sm:px-6 lg:grid-cols-2 lg:items-center lg:py-28">
          <div className="space-y-6">
            <div
              style={{ "--reveal-delay": "0ms" }}
              className="hero-reveal inline-flex items-center gap-2 rounded-full border border-gold/40 bg-gold/10 px-3.5 py-1 text-xs font-medium text-gold backdrop-blur-sm"
            >
              <Scissors className="h-3.5 w-3.5" />
              TRIMORA — Find your style. Own your look.
            </div>

            <h1
              style={{ "--reveal-delay": "110ms" }}
              className="hero-curtain font-display text-4xl font-semibold leading-tight tracking-tight sm:text-5xl lg:text-6xl"
            >
              Find Your{" "}
              <span className="gold-glint-text bg-gradient-to-r from-white via-gold-light to-gold bg-clip-text text-transparent">
                Perfect Hairstyle
              </span>
            </h1>

            <p
              style={{ "--reveal-delay": "220ms" }}
              className="hero-reveal max-w-xl font-sans text-base font-normal leading-relaxed text-neutral-300"
            >
              Discover hairstyles that match your face shape and personal style.
            </p>

            <div
              style={{ "--reveal-delay": "310ms" }}
              className="hero-reveal flex flex-wrap gap-4 pt-2"
            >
              <Link
                to="/styles"
                className="btn-gold btn-shimmer group px-6 py-3 text-sm font-semibold shadow-lg shadow-gold/15 transition-all duration-300 hover:-translate-y-0.5 hover:shadow-gold/35"
              >
                <Sparkles className="h-4 w-4 transition-transform duration-300 group-hover:rotate-12" />
                Explore Hairstyles
                <ArrowRight className="h-4 w-4 transition-transform duration-300 group-hover:translate-x-1" />
              </Link>
              <Link
                to="/book"
                className="btn-outline-gold px-6 py-3 text-sm font-semibold transition-all duration-300 hover:-translate-y-0.5"
              >
                Book Appointment
              </Link>
            </div>

            <div
              style={{ "--reveal-delay": "390ms" }}
              className="hero-reveal flex flex-wrap gap-6 pt-4 text-xs text-neutral-400"
            >
              <span className="inline-flex items-center gap-1.5">
                <ShieldCheck className="h-4 w-4 text-gold" /> Consent-First Face Privacy
              </span>
              <span>• 6 Face Shapes Supported</span>
              <span>• Razorpay UPI, Cards & NetBanking</span>
            </div>
          </div>

          {/* 3D Tilt + Viewfinder Reticle AI Card */}
          <div
            style={{
              "--reveal-delay": "220ms",
              transform: `perspective(1100px) rotateX(${pointer.tiltX}deg) rotateY(${pointer.tiltY}deg)`,
              transition: "transform 220ms ease-out",
            }}
            className="hero-reveal"
          >
            <div className="card-dark animate-float-slow relative overflow-hidden border-gold/30 p-6 shadow-2xl shadow-black/75 sm:p-8">
              {/* Viewfinder Corner Reticles */}
              <span aria-hidden="true" className="pointer-events-none absolute left-3 top-3 h-3 w-3 border-l-2 border-t-2 border-gold/60" />
              <span aria-hidden="true" className="pointer-events-none absolute right-3 top-3 h-3 w-3 border-r-2 border-t-2 border-gold/60" />
              <span aria-hidden="true" className="pointer-events-none absolute bottom-3 left-3 h-3 w-3 border-b-2 border-l-2 border-gold/60" />
              <span aria-hidden="true" className="pointer-events-none absolute bottom-3 right-3 h-3 w-3 border-b-2 border-r-2 border-gold/60" />

              {/* Live AI Scanner Beam */}
              <div
                aria-hidden="true"
                className="ai-scan-line pointer-events-none absolute left-0 right-0 h-0.5 bg-gradient-to-r from-transparent via-gold to-transparent shadow-[0_0_16px_rgba(212,175,55,0.95)]"
              />

              <div className="mb-6 flex flex-wrap items-center justify-between gap-2 border-b border-neutral-800 pb-4">
                <div>
                  <p className="inline-flex items-center gap-2 text-xs uppercase tracking-widest text-gold">
                    <span className="h-2 w-2 animate-pulse rounded-full bg-gold shadow-[0_0_8px_#D4AF37]" />
                    Live AI Diagnostic
                  </p>
                  <h3 className="font-display text-xl font-medium">468-Landmark Geometry</h3>
                </div>
                <div className="flex items-center gap-2.5">
                  {/* Animated Biometric Signal Bars */}
                  <div aria-hidden="true" className="flex h-4 items-end gap-0.5">
                    <span className="pulse-bar h-2 w-0.5 rounded-full bg-gold" style={{ animationDelay: "0ms" }} />
                    <span className="pulse-bar h-3.5 w-0.5 rounded-full bg-gold" style={{ animationDelay: "180ms" }} />
                    <span className="pulse-bar h-4 w-0.5 rounded-full bg-gold" style={{ animationDelay: "360ms" }} />
                    <span className="pulse-bar h-2.5 w-0.5 rounded-full bg-gold" style={{ animationDelay: "540ms" }} />
                  </div>
                  <span className="rounded-full border border-gold/30 bg-gold/15 px-3 py-1 text-xs font-semibold text-gold">
                    OpenCV + MediaPipe
                  </span>
                </div>
              </div>

              <div className="grid grid-cols-1 gap-4 text-sm sm:grid-cols-2">
                {diagnosticTiles.map(([heading, sub]) => (
                  <div
                    key={heading}
                    className="group rounded-xl border border-neutral-800 bg-obsidian/70 p-4 transition-all duration-300 hover:-translate-y-0.5 hover:border-gold/60 hover:bg-obsidian hover:shadow-[0_0_20px_rgba(212,175,55,0.08)]"
                  >
                    <p className="font-semibold text-gold transition-colors group-hover:text-gold-light">
                      {heading}
                    </p>
                    <p className="mt-1 text-xs text-neutral-400">{sub}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Cinematic Studio Ticker */}
      <div className="overflow-hidden border-y border-gold/25 bg-charcoal py-3 text-xs font-semibold uppercase tracking-[0.22em] text-gold-light">
        <div className="marquee-track">
          {[...marqueeItems, ...marqueeItems].map((item, idx) => (
            <span key={`${item}-${idx}`} className="inline-flex items-center gap-6 px-6">
              <span>{item}</span>
              <span className="h-1 w-1 rounded-full bg-gold" />
            </span>
          ))}
        </div>
      </div>

      {/* Workflow Steps */}
      <section ref={workflowRef} className="mx-auto max-w-7xl px-4 py-16 sm:px-6">
        <div
          style={{ "--reveal-delay": "0ms" }}
          className={`scroll-reveal mb-10 text-center ${workflowVisible ? "is-visible" : ""}`}
        >
          <p className="text-xs font-semibold uppercase tracking-widest text-gold-dark">
            Seamless Grooming Workflow
          </p>
          <h2 className="mt-2 font-display text-3xl font-medium text-obsidian">
            From Portrait to Chair in 4 Steps
          </h2>
        </div>

        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {steps.map((step, idx) => {
            const Icon = step.icon;
            return (
              <div
                key={step.title}
                style={{ "--reveal-delay": `${(idx + 1) * 110}ms` }}
                className={`scroll-reveal card-luxury group relative overflow-hidden p-6 transition-all duration-300 hover:-translate-y-2 hover:border-gold hover:shadow-2xl ${
                  workflowVisible ? "is-visible" : ""
                }`}
              >
                <span
                  aria-hidden="true"
                  className="pointer-events-none absolute right-4 top-3 font-display text-4xl font-semibold text-neutral-100 transition-colors duration-300 group-hover:text-gold/15"
                >
                  {step.num}
                </span>
                <div
                  aria-hidden="true"
                  className="pointer-events-none absolute inset-x-0 top-0 h-0.5 origin-left scale-x-0 bg-gradient-to-r from-gold-dark via-gold to-gold-light transition-transform duration-300 group-hover:scale-x-100"
                />
                <div className="relative mb-4 flex h-11 w-11 items-center justify-center rounded-xl bg-obsidian text-gold transition-all duration-300 group-hover:scale-110 group-hover:bg-gold group-hover:text-obsidian">
                  <Icon className="h-5 w-5" />
                </div>
                <h3 className="relative font-display text-lg font-medium text-obsidian">
                  {step.title}
                </h3>
                <p className="relative mt-2 text-sm leading-relaxed text-neutral-600">{step.desc}</p>
              </div>
            );
          })}
        </div>
      </section>

      {/* Cinematic Closing Showcase Banner */}
      <section ref={ctaRef} className="mx-auto max-w-7xl px-4 pb-16 sm:px-6">
        <div
          style={{ "--reveal-delay": "80ms" }}
          className={`scroll-reveal relative overflow-hidden rounded-3xl border border-gold/30 bg-obsidian px-6 py-12 text-center text-white shadow-2xl sm:px-12 ${
            ctaVisible ? "is-visible" : ""
          }`}
        >
          <div
            aria-hidden="true"
            className="ambient-orb pointer-events-none absolute -left-20 -top-20 h-64 w-64 rounded-full bg-gold/15 blur-3xl"
          />
          <div
            aria-hidden="true"
            className="ambient-orb-reverse pointer-events-none absolute -bottom-20 -right-20 h-64 w-64 rounded-full bg-gold/15 blur-3xl"
          />
          <p className="relative text-xs font-semibold uppercase tracking-[0.25em] text-gold">
            TRIMORA Studio Experience
          </p>
          <h2 className="relative mt-3 font-display text-2xl font-medium sm:text-3xl">
            Step Into Your Signature Look
          </h2>
          <p className="relative mx-auto mt-3 max-w-xl text-sm text-neutral-300">
            Scan your face geometry in seconds, preview tailored haircuts, and reserve your master barber online.
          </p>
          <div className="relative mt-7 flex flex-wrap justify-center gap-4">
            <Link
              to="/analyze"
              className="btn-gold btn-shimmer px-6 py-3 text-sm font-semibold shadow-lg shadow-gold/15 transition-all duration-300 hover:-translate-y-0.5"
            >
              <Camera className="h-4 w-4" />
              Start AI Face Scan
            </Link>
            <Link
              to="/styles"
              className="btn-outline-gold px-6 py-3 text-sm font-semibold transition-all duration-300 hover:-translate-y-0.5"
            >
              Browse Hairstyle Catalogue
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
}
