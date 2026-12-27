
import { useEffect, useState } from "react";
import {
  Activity,
  AudioWaveform,
  BarChart3,
  BrainCircuit,
  CheckCircle2,
  ChevronRight,
  FlaskConical,
  Languages,
  Menu,
  Microscope,
  RefreshCw,
  ShieldCheck,
  Zap,
} from "lucide-react";

import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

const API = "http://127.0.0.1:8000/api/dashboard";

type Data = Record<string, any>;

type Theme = "light" | "dark" | "system";

const [theme, setTheme] = useState<Theme>(() => {
  return (localStorage.getItem("theme") as Theme) || "system";
});

useEffect(() => {
  const root = document.documentElement;

  const applyTheme = () => {
    const isDark = window.matchMedia(
      "(prefers-color-scheme: dark)"
    ).matches;

    const resolvedTheme =
      theme === "system"
        ? isDark ? "dark" : "light"
        : theme;

    root.setAttribute("data-theme", resolvedTheme);
    root.style.colorScheme = resolvedTheme;
  };

  applyTheme();

  const media = window.matchMedia(
    "(prefers-color-scheme: dark)"
  );

  media.addEventListener("change", applyTheme);

  return () => media.removeEventListener("change", applyTheme);
}, [theme]);

function changeTheme(newTheme: Theme) {
  setTheme(newTheme);
  localStorage.setItem("theme", newTheme);
}

function getInitialTheme(): ThemeMode {
  const saved = localStorage.getItem("vaanibench-theme");

  if (saved === "light" || saved === "dark" || saved === "system") {
    return saved;
  }

  return "system";
}

const languageNames: Record<string, string> = {
  "hi-IN": "Hindi",
  "en-IN": "English",
  "ta-IN": "Tamil",
  "bn-IN": "Bengali",
};

const formatNumber = (value: number | undefined, digits = 3) =>
  typeof value === "number" ? value.toFixed(digits) : "—";

function SectionTitle({
  title,
  description,
}: {
  title: string;
  description: string;
}) {
  return (
    <div className="mb-6">
      <h2 className="text-xl font-medium tracking-tight text-[#292722]">
        {title}
      </h2>
      <p className="mt-1.5 text-sm text-[#858078]">{description}</p>
    </div>
  );
}

function Metric({
  label,
  value,
  detail,
}: {
  label: string;
  value: string;
  detail: string;
}) {
  return (
    <div className="border-t border-[#E7E3DB] pt-4">
      <p className="text-[11px] uppercase tracking-[0.13em] text-[#918B81]">
        {label}
      </p>
      <p className="mt-3 font-serif text-4xl tracking-tight text-[#292722]">
        {value}
      </p>
      <p className="mt-2 text-xs text-[#918B81]">{detail}</p>
    </div>
  );
}

function App() {
  const [theme, setTheme] = useState<ThemeMode>(getInitialTheme);

  const [systemDark, setSystemDark] = useState(
    () => window.matchMedia("(prefers-color-scheme: dark)").matches
  );

  const resolvedTheme =
    theme === "system" ? (systemDark ? "dark" : "light") : theme;

  useEffect(() => {
    localStorage.setItem("vaanibench-theme", theme);
  }, [theme]);

  useEffect(() => {
    const media = window.matchMedia("(prefers-color-scheme: dark)");

    const updateTheme = (event: MediaQueryListEvent) => {
      setSystemDark(event.matches);
    };

    setSystemDark(media.matches);
    media.addEventListener("change", updateTheme);

    return () => media.removeEventListener("change", updateTheme);
  }, []);  
  const [overview, setOverview] = useState<Data | null>(null);
  const [benchmark, setBenchmark] = useState<Data | null>(null);
  const [languages, setLanguages] = useState<Data[]>([]);
  const [statistics, setStatistics] = useState<Data | null>(null);
  const [recommendations, setRecommendations] = useState<Data | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadDashboard() {
    setLoading(true);
    setError("");

    try {
      const endpoints = [
        "overview",
        "benchmark",
        "languages",
        "statistics",
        "recommendations",
      ];

      const responses = await Promise.all(
        endpoints.map(async (endpoint) => {
          const response = await fetch(`${API}/${endpoint}`);
          if (!response.ok) {
            throw new Error(`${endpoint}: HTTP ${response.status}`);
          }
          return response.json();
        })
      );

      setOverview(responses[0]);
      setBenchmark(responses[1]);
      setLanguages(responses[2].languages ?? []);
      setStatistics(responses[3]);
      setRecommendations(responses[4]);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Unable to load dashboard data."
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadDashboard();
  }, []);

  const models: Data[] = benchmark?.models ?? overview?.models ?? [];

  const pro = models.find((m) => m.model === "bulbul:v4-pro");
  const flash = models.find((m) => m.model === "bulbul:v4-flash");

  const languageCodes = overview?.metadata?.languages ?? [];

  const languageData = languageCodes.map((code: string) => {
    const proLanguage = languages.find(
      (item) =>
        item.model === "bulbul:v4-pro" && item.language_code === code
    );
    const flashLanguage = languages.find(
      (item) =>
        item.model === "bulbul:v4-flash" && item.language_code === code
    );

    return {
      code,
      language: languageNames[code] ?? code,
      pro: proLanguage?.summary?.tts_latency?.median ?? 0,
      flash: flashLanguage?.summary?.tts_latency?.median ?? 0,
      proWer: proLanguage?.summary?.average_wer ?? 0,
      flashWer: flashLanguage?.summary?.average_wer ?? 0,
    };
  });

  const successfulGenerations = models.reduce(
    (sum, model) => sum + (model.successful_tests ?? 0),
    0
  );

  const uniqueSentences = overview?.metadata?.dataset_cases ?? 0;
  const languageCount = languageCodes.length;
  const significant = statistics?.summary?.significant_after_correction ?? 0;
  const totalHypotheses = statistics?.summary?.total_hypotheses ?? 0;

  const significantResults = statistics?.results?.filter(
    (item: Data) => item.significant_after_correction
  ) ?? [];

  const recommendationItems =
    recommendations?.recommendations ?? [];

  return (
    <div
      data-theme={resolvedTheme}
      className="min-h-screen bg-[#FAF9F5] text-[#292722]"
    >
      {/* HEADER */}
      <header className="sticky top-0 z-20 border-b border-[#E9E5DD] bg-[#FAF9F5]/95 backdrop-blur">
        <div className="mx-auto flex max-w-[1440px] items-center justify-between px-5 py-4 md:px-10">
          <a href="#overview" className="flex items-center gap-3">
            <AudioWaveform size={22} strokeWidth={1.6} className="text-[#C87555]" />
            <span className="font-serif text-xl tracking-tight">
              VaaniBench
            </span>
            <span className="hidden border-l border-[#DDD8CF] pl-3 text-[10px] uppercase tracking-[0.16em] text-[#928B80] sm:block">
              Research
            </span>
          </a>

          <nav className="hidden items-center gap-7 text-xs text-[#716C63] md:flex">
            <a href="#overview" className="hover:text-[#C87555]">Overview</a>
            <a href="#comparison" className="hover:text-[#C87555]">Comparison</a>
            <a href="#languages" className="hover:text-[#C87555]">Languages</a>
            <a href="#statistics" className="hover:text-[#C87555]">Statistics</a>
            <a href="#recommendations" className="hover:text-[#C87555]">Insights</a>
          </nav>

          <select
            value={theme}
            onChange={(e) => setTheme(e.target.value as ThemeMode)}
            aria-label="Select dashboard theme"
            className="cursor-pointer rounded-full border border-[#E5E0D7] bg-transparent px-3 py-2 text-xs text-[#777168] outline-none"
          >
            <option value="light">☀ Light</option>
            <option value="dark">☾ Dark</option>
            <option value="system">◐ System</option>
          </select>

          <button
            onClick={loadDashboard}
            disabled={loading}
            className="flex items-center gap-2 rounded-full border border-[#E5E0D7] px-3 py-2 text-xs text-[#625D54] transition hover:border-[#C87555] hover:text-[#C87555] disabled:opacity-50"
          >
            <RefreshCw size={13} className={loading ? "animate-spin" : ""} />
            <span className="hidden sm:inline">Refresh</span>
          </button>
        </div>
      </header>

      <main id="overview" className="mx-auto max-w-[1440px] px-5 md:px-10">
        {/* INTRO */}
        <section className="border-b border-[#E9E5DD] py-14 md:py-20">
          <div className="flex flex-wrap items-center gap-3 text-[10px] uppercase tracking-[0.16em] text-[#938C81]">
            <span className="flex items-center gap-2">
              <span className="h-1.5 w-1.5 rounded-full bg-[#7C9976]" />
              Research environment
            </span>
            <span>·</span>
            <span>Multilingual speech evaluation</span>
          </div>

          <div className="mt-7 grid gap-8 lg:grid-cols-[1.4fr_0.6fr] lg:items-end">
            <div>
              <h1 className="max-w-3xl font-serif text-5xl leading-[1.08] tracking-tight text-[#292722] md:text-7xl">
                Speech intelligence,
                <br />
                <span className="italic text-[#C87555]">measured precisely.</span>
              </h1>

              <p className="mt-6 max-w-xl text-sm leading-7 text-[#777168] md:text-base">
                An experimental platform for evaluating multilingual
                text-to-speech systems through reproducible benchmarks,
                statistical validation and evidence-based comparisons.
              </p>
            </div>

            <div className="border-l border-[#E4DED4] pl-5 lg:ml-auto">
              <p className="text-[10px] uppercase tracking-[0.16em] text-[#938C81]">
                Current experiment
              </p>
              <p className="mt-3 font-serif text-2xl">Bulbul V4</p>
              <p className="mt-1 text-xs text-[#898277]">
                Pro vs Flash · Multilingual
              </p>
              <p className="mt-5 text-xs text-[#7C9976]">
                <CheckCircle2 size={13} className="mr-1 inline" />
                {loading ? "Loading results" : error ? "Data unavailable" : "Benchmark loaded"}
              </p>
            </div>
          </div>
        </section>

        {/* ERROR / LOADING */}
        {error && (
          <div className="my-6 border border-[#D9A18D] bg-[#F7EDE7] p-4 text-sm text-[#9B543C]">
            Could not load dashboard data: {error}.
            <button onClick={loadDashboard} className="ml-2 underline">
              Retry
            </button>
          </div>
        )}

        {loading && !overview && (
          <div className="py-10 text-sm text-[#898277]">
            Loading benchmark results...
          </div>
        )}

        {/* METRICS */}
        <section className="grid grid-cols-2 gap-x-8 gap-y-9 py-10 md:grid-cols-4 md:gap-10 md:py-12">
          <Metric
            label="Total generations"
            value={loading ? "—" : successfulGenerations.toLocaleString()}
            detail="Across both models"
          />
          <Metric
            label="Test sentences"
            value={loading ? "—" : uniqueSentences.toString()}
            detail="Unique multilingual samples"
          />
          <Metric
            label="Languages"
            value={loading ? "—" : String(languageCount).padStart(2, "0")}
            detail="Indian language evaluation"
          />
          <Metric
            label="Significant findings"
            value={loading ? "—" : `${significant} / ${totalHypotheses}`}
            detail="After Holm–Bonferroni correction"
          />
        </section>

        {/* MODEL COMPARISON */}
        <section id="comparison" className="scroll-mt-24 border-t border-[#E9E5DD] py-12">
          <div className="flex flex-wrap items-end justify-between gap-4">
            <div>
              <p className="mb-2 text-[10px] uppercase tracking-[0.16em] text-[#C87555]">
                01 / Model evaluation
              </p>
              <SectionTitle
                title="The models"
                description="Two speech synthesis models, evaluated under the same test conditions."
              />
            </div>
            <span className="mb-6 text-xs text-[#938C81]">Sarvam AI · Bulbul</span>
          </div>

          <div className="grid gap-8 md:grid-cols-2">
            {[
              { model: pro, name: "Bulbul V4 Pro", role: "Baseline" },
              { model: flash, name: "Bulbul V4 Flash", role: "Candidate" },
            ].map(({ model, name, role }) => (
              <div key={name} className="border-t-2 border-[#C87555] pt-5">
                <div className="flex items-start justify-between">
                  <div>
                    <h3 className="font-serif text-2xl">{name}</h3>
                    <p className="mt-1 text-xs text-[#938C81]">{role}</p>
                  </div>
                  <AudioWaveform size={20} className="text-[#C87555]" strokeWidth={1.4} />
                </div>

                <div className="mt-8 flex items-end gap-2">
                  <span className="font-serif text-4xl">
                    {model?.successful_tests ?? "—"}
                  </span>
                  <span className="pb-1 text-sm text-[#938C81]">
                    / {model?.expected_tests ?? "—"} successful tests
                  </span>
                </div>

                <div className="mt-4 h-1 bg-[#EAE5DC]">
                  <div
                    className="h-full bg-[#C87555]"
                    style={{
                      width: `${model?.expected_tests
                        ? (model.successful_tests / model.expected_tests) * 100
                        : 0}%`,
                    }}
                  />
                </div>

                <div className="mt-3 flex justify-between text-xs text-[#938C81]">
                  <span>{model?.status ?? "Awaiting data"}</span>
                  <span>{model?.failed_tests ?? 0} failures</span>
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* LATENCY CHART */}
        <section className="border-t border-[#E9E5DD] py-12">
          <p className="mb-2 text-[10px] uppercase tracking-[0.16em] text-[#C87555]">
            02 / Performance
          </p>
          <SectionTitle
            title="Generation speed"
            description="Median TTS latency across languages. Lower values indicate faster generation."
          />

          <div className="h-[300px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={languageData} barGap={8}>
                <CartesianGrid stroke="#EAE5DC" strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="language" tick={{ fill: "#827B71", fontSize: 12 }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fill: "#827B71", fontSize: 11 }} axisLine={false} tickLine={false} />
                <Tooltip
                  contentStyle={{
                    background: "#FFFDF9",
                    border: "1px solid #E6E0D7",
                    borderRadius: "8px",
                    color: "#292722",
                    fontSize: "12px",
                  }}
                />
                <Legend wrapperStyle={{ fontSize: "12px", color: "#777168" }} />
                <Bar dataKey="pro" name="Bulbul V4 Pro" fill="#C87555" radius={[3, 3, 0, 0]} />
                <Bar dataKey="flash" name="Bulbul V4 Flash" fill="#A7A195" radius={[3, 3, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <p className="mt-3 text-xs text-[#938C81]">
            Unit: seconds · Source: benchmark report
          </p>
        </section>

        {/* WER CHART */}
        <section className="border-t border-[#E9E5DD] py-12">
          <p className="mb-2 text-[10px] uppercase tracking-[0.16em] text-[#C87555]">
            03 / Recognition accuracy
          </p>
          <SectionTitle
            title="Word error rate"
            description="Observed WER by language. Lower values indicate fewer recognition errors."
          />

          <div className="h-[300px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={languageData} barGap={8}>
                <CartesianGrid stroke="#EAE5DC" strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="language" tick={{ fill: "#827B71", fontSize: 12 }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fill: "#827B71", fontSize: 11 }} axisLine={false} tickLine={false} />
                <Tooltip
                  contentStyle={{
                    background: "#FFFDF9",
                    border: "1px solid #E6E0D7",
                    borderRadius: "8px",
                    fontSize: "12px",
                  }}
                />
                <Legend wrapperStyle={{ fontSize: "12px" }} />
                <Bar dataKey="proWer" name="Bulbul V4 Pro" fill="#C87555" radius={[3, 3, 0, 0]} />
                <Bar dataKey="flashWer" name="Bulbul V4 Flash" fill="#A7A195" radius={[3, 3, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <p className="mt-3 text-xs text-[#938C81]">
            Unit: percentage · Descriptive results, not proof of statistical superiority.
          </p>
        </section>

        {/* LANGUAGE TABLE */}
        <section id="languages" className="scroll-mt-24 border-t border-[#E9E5DD] py-12">
          <p className="mb-2 text-[10px] uppercase tracking-[0.16em] text-[#C87555]">
            04 / Language analysis
          </p>
          <SectionTitle
            title="Performance across languages"
            description="Observed WER and median generation latency for each language."
          />

          <div className="overflow-x-auto">
            <table className="w-full min-w-[580px] text-left text-sm">
              <thead>
                <tr className="border-b border-[#E4DED4] text-[10px] uppercase tracking-[0.12em] text-[#938C81]">
                  <th className="py-4 font-medium">Language</th>
                  <th className="py-4 font-medium">Pro WER</th>
                  <th className="py-4 font-medium">Flash WER</th>
                  <th className="py-4 font-medium">Pro latency</th>
                  <th className="py-4 font-medium">Flash latency</th>
                </tr>
              </thead>
              <tbody>
                {languageData.map((item) => (
                  <tr key={item.code} className="border-b border-[#ECE8E0] last:border-0">
                    <td className="py-5">
                      <span className="font-medium">{item.language}</span>
                      <span className="ml-2 text-xs text-[#A19A8F]">{item.code}</span>
                    </td>
                    <td className="py-5 tabular-nums">{formatNumber(item.proWer)}%</td>
                    <td className="py-5 tabular-nums">{formatNumber(item.flashWer)}%</td>
                    <td className="py-5 tabular-nums">{formatNumber(item.pro, 4)}s</td>
                    <td className="py-5 tabular-nums">{formatNumber(item.flash, 4)}s</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        {/* STATISTICS */}
        <section id="statistics" className="scroll-mt-24 border-t border-[#E9E5DD] py-12">
          <p className="mb-2 text-[10px] uppercase tracking-[0.16em] text-[#C87555]">
            05 / Statistical validation
          </p>
          <SectionTitle
            title="Evidence, not assumptions."
            description="Statistical tests and multiple-testing correction for the model comparison."
          />

          <div className="grid gap-8 border-y border-[#E4DED4] py-7 sm:grid-cols-3">
            <div>
              <p className="font-serif text-4xl">{significant} / {totalHypotheses}</p>
              <p className="mt-2 text-xs text-[#898277]">Significant hypotheses</p>
            </div>
            <div>
              <p className="font-serif text-4xl">
                {statistics?.statistical_method?.bootstrap_iterations?.toLocaleString() ?? "—"}
              </p>
              <p className="mt-2 text-xs text-[#898277]">Bootstrap iterations</p>
            </div>
            <div>
              <p className="font-serif text-4xl">50</p>
              <p className="mt-2 text-xs text-[#898277]">Sentence clusters per language</p>
            </div>
          </div>

          <div className="mt-8 overflow-x-auto">
            <table className="w-full min-w-[500px] text-left text-sm">
              <thead>
                <tr className="border-b border-[#E4DED4] text-[10px] uppercase tracking-[0.12em] text-[#938C81]">
                  <th className="py-3 font-medium">Language</th>
                  <th className="py-3 font-medium">Metric</th>
                  <th className="py-3 font-medium">Adjusted p-value</th>
                  <th className="py-3 font-medium">Result</th>
                </tr>
              </thead>
              <tbody>
                {(statistics?.results ?? []).map((item: Data, index: number) => (
                  <tr key={`${item.language_code}-${item.metric}-${index}`} className="border-b border-[#ECE8E0]">
                    <td className="py-3">{languageNames[item.language_code] ?? item.language_code}</td>
                    <td className="py-3">{item.metric?.toUpperCase()}</td>
                    <td className="py-3 font-mono text-xs">
                      {formatNumber(item.adjusted_p_value, 6)}
                    </td>
                    <td className="py-3">
                      <span className={item.significant_after_correction ? "text-[#63845F]" : "text-[#999287]"}>
                        {item.significant_after_correction ? "Significant" : "Not significant"}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <p className="mt-5 max-w-3xl text-xs leading-6 text-[#898277]">
            Repetitions were averaged within sentences for inference.
            Wilcoxon tests used sentence-level paired observations.
            Cluster bootstrap resampled sentences, and Holm–Bonferroni
            correction was applied across 16 hypotheses. Accuracy differences
            did not reach statistical significance after correction.
          </p>
        </section>

        {/* RECOMMENDATIONS */}
        <section id="recommendations" className="scroll-mt-24 border-t border-[#E9E5DD] py-12">
          <p className="mb-2 text-[10px] uppercase tracking-[0.16em] text-[#C87555]">
            06 / Research insights
          </p>
          <SectionTitle
            title="What the evidence suggests"
            description="Recommendations based on measured performance and statistical evidence."
          />

          <div className="grid gap-8 md:grid-cols-2">
            <div className="border-t-2 border-[#C87555] pt-5">
              <div className="flex items-center gap-2 text-xs text-[#C87555]">
                <ShieldCheck size={16} />
                Quality-oriented choice
              </div>
              <h3 className="mt-4 font-serif text-3xl">Bulbul V4 Pro</h3>
              <p className="mt-3 text-sm leading-7 text-[#777168]">
                Lower observed WER across all four evaluated languages and
                lower or equal observed CER. The accuracy differences were
                not statistically significant after correction.
              </p>
            </div>

            <div className="border-t-2 border-[#A7A195] pt-5">
              <div className="flex items-center gap-2 text-xs text-[#827B71]">
                <Zap size={16} />
                Speed-oriented choice
              </div>
              <h3 className="mt-4 font-serif text-3xl">Bulbul V4 Flash</h3>
              <p className="mt-3 text-sm leading-7 text-[#777168]">
                Lower median TTS latency across all four languages, with
                statistically significant improvements after correction.
              </p>
            </div>
          </div>

          {recommendationItems.length > 0 && (
            <div className="mt-10 border-t border-[#E4DED4] pt-6">
              <h3 className="mb-4 text-sm font-medium">Language-specific recommendations</h3>
              <div className="grid gap-3 sm:grid-cols-2">
                {recommendationItems.map((item: Data) => (
                  <div key={item.language_code ?? item.model} className="flex items-center justify-between border-b border-[#ECE8E0] py-3">                       
                    <span className="text-sm">
                      {languageNames[item.language_code] ?? item.language_code}
                    </span>
                    <span className="text-xs text-[#C87555] text-right">
                      {typeof item.recommendation === "string"
                        ? item.recommendation
                        : typeof item.performance_winner === "string"
                          ? item.performance_winner
                          : `${item.model ?? "Model"} · ${
                              item.eligible ? "Eligible" : "Not eligible"
                            } · Score ${item.score ?? "N/A"}`}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </section>

        {/* FOOTER */}
        <footer className="flex flex-wrap items-center justify-between gap-4 border-t border-[#E9E5DD] py-8 text-xs text-[#938C81]">
          <div className="flex items-center gap-2">
            <AudioWaveform size={16} className="text-[#C87555]" />
            <span className="font-serif text-base text-[#292722]">VaaniBench AI</span>
          </div>
          <span>Multilingual speech evaluation · Research dashboard</span>
          <span>Powered by Sarvam AI</span>
        </footer>
      </main>
    </div>
  );
}

export default App;
