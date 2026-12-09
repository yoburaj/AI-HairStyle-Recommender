import { useEffect, useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { useNavigate } from "react-router-dom";
import { Eye, Sparkles, Trash2 } from "lucide-react";
import axiosClient from "../api/axiosClient";
import BeforeAfterSlider from "../components/BeforeAfterSlider";
import { fetchAnalysisHistory, fetchHairstyles } from "../store/aiSlice";
import { extractErrorMessage } from "../utils/errorUtils";
import { resolveMediaUrl } from "../utils/mediaUrl";

export default function VirtualPreviewPage() {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { currentAnalysis, history, hairstyles, selectedHairstyle } = useSelector(
    (state) => state.ai
  );

  const [analysisId, setAnalysisId] = useState(currentAnalysis?.id || "");
  const [hairstyleId, setHairstyleId] = useState(selectedHairstyle?.id || "");
  const [activePreview, setActivePreview] = useState(null);
  const [savedPreviews, setSavedPreviews] = useState([]);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState("");

  const loadSaved = async () => {
    try {
      const { data } = await axiosClient.get("/previews");
      setSavedPreviews(data);
    } catch {
      /* handled cleanly */
    }
  };

  useEffect(() => {
    dispatch(fetchAnalysisHistory());
    dispatch(fetchHairstyles());
    loadSaved();
  }, [dispatch]);

  useEffect(() => {
    if (!analysisId && currentAnalysis?.id) setAnalysisId(currentAnalysis.id);
    if (!hairstyleId && selectedHairstyle?.id) setHairstyleId(selectedHairstyle.id);
  }, [currentAnalysis, selectedHairstyle, analysisId, hairstyleId]);

  const handleGenerate = async () => {
    if (!analysisId || !hairstyleId) return;
    setGenerating(true);
    setError("");
    try {
      const { data } = await axiosClient.post("/previews/generate", {
        face_analysis_id: analysisId,
        hairstyle_id: hairstyleId,
        save_preview: true,
      });
      setActivePreview(data);
      loadSaved();
    } catch (err) {
      setError(extractErrorMessage(err, "Could not generate virtual preview."));
    } finally {
      setGenerating(false);
    }
  };

  const handleDeletePreview = async (id) => {
    setError("");
    try {
      await axiosClient.delete(`/previews/${id}`);
      setSavedPreviews((prev) => prev.filter((p) => p.id !== id));
      if (activePreview?.id === id) setActivePreview(null);
    } catch (err) {
      setError(extractErrorMessage(err, "Could not delete preview."));
    }
  };

  const currentStyleObj = hairstyles.find((h) => h.id === hairstyleId);

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6">
      <div className="mb-8 flex flex-wrap items-end justify-between gap-4">
        <div>
          
          <h1 className="font-display text-3xl font-semibold text-obsidian">
            Before & After Hairstyle Preview
          </h1>
        </div>
        <button onClick={() => navigate("/book")} className="btn-gold">
          Proceed to Appointment Booking →
        </button>
      </div>

      <div className="grid gap-8 lg:grid-cols-12">
        <div className="card-luxury space-y-5 p-6 lg:col-span-4">
          <h2 className="font-display text-xl font-medium">Configure Preview</h2>
          <div>
            <label className="mb-1 block text-xs font-semibold uppercase text-neutral-600">
              Your Face Photo Scan
            </label>
            <select
              value={analysisId}
              onChange={(e) => setAnalysisId(e.target.value)}
              className="input-luxury"
            >
              <option value="">Select a saved face scan...</option>
              {history.map((item) => (
                <option key={item.id} value={item.id}>
                  {item.detected_face_shape.toUpperCase()} ({new Date(item.created_at).toLocaleDateString()})
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="mb-1 block text-xs font-semibold uppercase text-neutral-600">
              Hairstyle to Preview
            </label>
            <select
              value={hairstyleId}
              onChange={(e) => setHairstyleId(e.target.value)}
              className="input-luxury"
            >
              <option value="">Select a hairstyle...</option>
              {hairstyles.map((h) => (
                <option key={h.id} value={h.id}>
                  {h.name} ({h.category})
                </option>
              ))}
            </select>
          </div>

          {error && (
            <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
              {error}
            </div>
          )}

          <button
            type="button"
            disabled={!analysisId || !hairstyleId || generating}
            onClick={handleGenerate}
            className="btn-gold w-full"
          >
            <Sparkles className="h-4 w-4" />
            {generating ? "Rendering Preview..." : "Generate & Save Preview"}
          </button>

          {history.length === 0 && (
            <p className="text-xs text-neutral-500">
              Need a face scan first?{" "}
              <button
                type="button"
                onClick={() => navigate("/analyze")}
                className="font-semibold text-gold-dark underline"
              >
                Upload your face photo →
              </button>
            </p>
          )}
        </div>

        <div className="lg:col-span-8">
          {activePreview ? (
            <div className="card-luxury p-6">
              <BeforeAfterSlider
                originalUrl={resolveMediaUrl(activePreview.original_image_url)}
                previewUrl={resolveMediaUrl(activePreview.preview_image_url)}
                hairstyleName={
                  activePreview.preview_metadata?.hairstyle_name ||
                  currentStyleObj?.name ||
                  "Selected Style"
                }
              />
            </div>
          ) : (
            <div className="card-luxury flex h-80 flex-col items-center justify-center p-8 text-center text-neutral-500">
              <Eye className="mb-3 h-10 w-10 text-gold-dark" />
              <p className="text-sm">
                Select your uploaded face scan and a recommended hairstyle to compare before-and-after
                previews.
              </p>
            </div>
          )}

          {savedPreviews.length > 0 && (
            <div className="card-luxury mt-6 p-6">
              <h3 className="font-display text-lg font-medium">Saved Preview Gallery</h3>
              <div className="mt-4 grid gap-4 sm:grid-cols-3">
                {savedPreviews.map((pv) => (
                  <div
                    key={pv.id}
                    className="group relative overflow-hidden rounded-xl border border-neutral-200"
                  >
                    <button
                      type="button"
                      onClick={() => setActivePreview(pv)}
                      className="block w-full text-left"
                    >
                      <div className="h-64 w-full overflow-hidden bg-obsidian">
                        <img
                          src={resolveMediaUrl(pv.preview_image_url)}
                          alt="Saved virtual preview"
                          className="h-full w-full object-cover object-top"
                        />
                      </div>
                      <div className="p-2.5">
                        <p className="truncate text-xs font-semibold text-obsidian">
                          {pv.preview_metadata?.hairstyle_name || "Hairstyle Preview"}
                        </p>
                      </div>
                    </button>
                    <button
                      type="button"
                      onClick={() => handleDeletePreview(pv.id)}
                      className="absolute right-2 top-2 rounded-full bg-obsidian/80 p-1.5 text-white hover:text-red-400"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
