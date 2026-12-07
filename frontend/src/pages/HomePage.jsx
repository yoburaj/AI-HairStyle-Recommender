import { Link } from "react-router-dom";
import { CalendarCheck, Camera, Crown, Scissors, ShieldCheck, Sparkles } from "lucide-react";

const steps = [
  {
    icon: Camera,
    title: "1. AI Face Analysis",
    desc: "Upload a front-facing photo. MediaPipe & OpenCV measure facial geometry to classify your face shape and hair texture.",
  },
  {
    icon: Sparkles,
    title: "2. Bespoke Hairstyles",
    desc: "Receive ranked hairstyle recommendations with confidence scores, explanations, and virtual before-and-after previews.",
  },
  {
    icon: Scissors,
    title: "3. Services & Master Barbers",
    desc: "Choose grooming services with transparent INR pricing, select your preferred barber, and pick an available slot.",
  },
  {
    icon: CalendarCheck,
    title: "4. Instant Razorpay Checkout",
    desc: "Complete secure UPI, card, or net banking payments with verified confirmation and digital receipts.",
  },
];

export default function HomePage() {
  return (
    <div>
      {/* Hero */}
      <section className="relative overflow-hidden bg-obsidian text-white">
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_top_right,rgba(212,175,55,0.18),transparent_55%)]" />
        <div className="relative mx-auto grid max-w-7xl gap-12 px-4 py-20 sm:px-6 lg:grid-cols-2 lg:items-center lg:py-28">
          <div className="space-y-6">
            <div className="inline-flex items-center gap-2 rounded-full border border-gold/40 bg-gold/10 px-3.5 py-1 text-xs font-medium text-gold">
              <Crown className="h-3.5 w-3.5" />
              Precision AI Grooming Studio
            </div>
            <h1 className="font-display text-4xl font-bold leading-tight sm:text-5xl lg:text-6xl">
              Your Face Shape,{" "}
              <span className="text-gold">Mastered by AI</span> & Craftsmanship.
            </h1>
            <p className="max-w-xl text-base leading-relaxed text-neutral-300">
              Upload your portrait for instant anthropometric face-shape analysis, preview
              tailored hairstyles virtually before you sit in the chair, and book your barber
              with transparent INR pricing.
            </p>
            <div className="flex flex-wrap gap-4 pt-2">
              <Link to="/analyze" className="btn-gold px-6 py-3 text-sm">
                <Sparkles className="h-4 w-4" />
                Start AI Face Scan
              </Link>
              <Link to="/book" className="btn-outline-gold px-6 py-3 text-sm">
                Book Appointment
              </Link>
            </div>
            <div className="flex flex-wrap gap-6 pt-4 text-xs text-neutral-400">
              <span className="inline-flex items-center gap-1.5">
                <ShieldCheck className="h-4 w-4 text-gold" /> Consent-First Face Privacy
              </span>
              <span>• 6 Face Shapes Supported</span>
              <span>• Razorpay UPI, Cards & NetBanking</span>
            </div>
          </div>

          <div className="card-dark relative p-8">
            <div className="mb-6 flex items-center justify-between border-b border-neutral-800 pb-4">
              <div>
                <p className="text-xs uppercase tracking-widest text-gold">Live AI Diagnostic</p>
                <h3 className="font-display text-xl font-semibold">468-Landmark Geometry</h3>
              </div>
              <span className="rounded-full bg-gold/15 px-3 py-1 text-xs font-semibold text-gold">
                OpenCV + MediaPipe
              </span>
            </div>
            <div className="grid grid-cols-2 gap-4 text-sm">
              {[
                ["Oval & Round", "Crown elevation & structured taper"],
                ["Square & Diamond", "Softened angles & temple balance"],
                ["Heart & Oblong", "Forehead fringe & side proportion"],
                ["Virtual Preview", "Before & after slider in seconds"],
              ].map(([heading, sub]) => (
                <div key={heading} className="rounded-xl border border-neutral-800 bg-obsidian/70 p-4">
                  <p className="font-semibold text-gold">{heading}</p>
                  <p className="mt-1 text-xs text-neutral-400">{sub}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Workflow Steps */}
      <section className="mx-auto max-w-7xl px-4 py-16 sm:px-6">
        <div className="mb-10 text-center">
          <p className="text-xs font-semibold uppercase tracking-widest text-gold-dark">
            Seamless Grooming Workflow
          </p>
          <h2 className="mt-2 font-display text-3xl font-bold text-obsidian">
            From Portrait to Chair in 4 Steps
          </h2>
        </div>

        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {steps.map((step) => {
            const Icon = step.icon;
            return (
              <div key={step.title} className="card-luxury p-6 transition hover:border-gold">
                <div className="mb-4 flex h-11 w-11 items-center justify-center rounded-xl bg-obsidian text-gold">
                  <Icon className="h-5 w-5" />
                </div>
                <h3 className="font-display text-lg font-semibold text-obsidian">{step.title}</h3>
                <p className="mt-2 text-sm leading-relaxed text-neutral-600">{step.desc}</p>
              </div>
            );
          })}
        </div>
      </section>
    </div>
  );
}
