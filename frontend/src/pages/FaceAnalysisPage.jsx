import { useEffect, useRef, useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { useNavigate } from "react-router-dom";
import { Camera, CheckCircle2, Sparkles, Trash2, Upload } from "lucide-react";
import axiosClient from "../api/axiosClient";
import {
  analyzeFacePhoto,
  fetchAnalysisHistory,
  fetchRecommendations,
  setCurrentAnalysis,
} from "../store/aiSlice";
import { extractErrorMessage } from "../utils/errorUtils";
import { resolveMediaUrl } from "../utils/mediaUrl";
import classicSidePartImg from "../assets/classic-side-part.jpg";
import crewCutImg from "../assets/crew-cut.jpg";
import layeredPompadourImg from "../assets/layered-pompadour.jpg";
import midSkinFadeCropImg from "../assets/mid-skin-fade-crop.jpg";
import shoulderLengthTexturedFlowImg from "../assets/shoulder-length-textured-flow.jpg";
import taperedCurlyFringeImg from "../assets/tapered-curly-fringe.jpg";
import texturedQuiffImg from "../assets/textured-quiff.jpg";

const REFERENCE_HAIRSTYLES = [
  { src: classicSidePartImg, name: "Classic Side Part" },
  { src: crewCutImg, name: "Crew Cut" },
  { src: layeredPompadourImg, name: "Layered Pompadour" },
  { src: midSkinFadeCropImg, name: "Mid Skin Fade Crop" },
  { src: shoulderLengthTexturedFlowImg, name: "Shoulder-Length Textured Flow" },
  { src: taperedCurlyFringeImg, name: "Tapered Curly Fringe" },
  { src: texturedQuiffImg, name: "Textured Quiff" },
];

export default function FaceAnalysisPage() {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { currentAnalysis, history, analyzing, error } = useSelector((state) => state.ai);
  const { user } = useSelector((state) => state.auth);

  const [selectedFile, setSelectedFile] = useState(null);
  const [previewSrc, setPreviewSrc] = useState("");
  const [consentGiven, setConsentGiven] = useState(false);
  const [hairType, setHairType] = useState(user?.preferred_hair_type || "wavy");
  const [cameraActive, setCameraActive] = useState(false);
  const [localError, setLocalError] = useState("");
  const [tryOnImage, setTryOnImage] = useState("");
  const [tryOnStyleName, setTryOnStyleName] = useState("");
  const [selectedStyleName, setSelectedStyleName] = useState("");
  const [tryOnLoadingName, setTryOnLoadingName] = useState("");
  const [tryOnError, setTryOnError] = useState("");
  const videoRef = useRef(null);
  const streamRef = useRef(null);
  const objectUrlRef = useRef("");

  useEffect(() => {
    dispatch(fetchAnalysisHistory());
    return () => {
      if (streamRef.current) {
        streamRef.current.getTracks().forEach((t) => t.stop());
      }
      if (objectUrlRef.current) {
        URL.revokeObjectURL(objectUrlRef.current);
      }
    };
  }, [dispatch]);

  const handleFileChange = (file) => {
    if (!file) return;
    if (objectUrlRef.current) {
      URL.revokeObjectURL(objectUrlRef.current);
    }
    const nextUrl = URL.createObjectURL(file);
    objectUrlRef.current = nextUrl;
    setLocalError("");
    setSelectedFile(file);
    setPreviewSrc(nextUrl);
    setTryOnImage("");
    setTryOnStyleName("");
  };

  const startCamera = async () => {
    setLocalError("");
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "user" } });
      streamRef.current = stream;
      setCameraActive(true);
      setTimeout(() => {
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
        }
      }, 50);
    } catch {
      setLocalError("Unable to access webcam. Please upload a portrait photo instead.");
    }
  };

  const capturePhoto = () => {
    const video = videoRef.current;
    if (!video) return;
    const canvas = document.createElement("canvas");
    canvas.width = video.videoWidth || 640;
    canvas.height = video.videoHeight || 480;
    canvas.getContext("2d").drawImage(video, 0, 0, canvas.width, canvas.height);
    canvas.toBlob((blob) => {
      if (blob) {
        const captured = new File([blob], "webcam-face.jpg", { type: "image/jpeg" });
        handleFileChange(captured);
      }
      if (streamRef.current) {
        streamRef.current.getTracks().forEach((t) => t.stop());
      }
      setCameraActive(false);
    }, "image/jpeg", 0.92);
  };

  const handleAnalyze = async (e) => {
    e.preventDefault();
    if (!selectedFile || !consentGiven) return;
    const res = await dispatch(
      analyzeFacePhoto({ file: selectedFile, consentGiven, declaredHairType: hairType })
    );
    if (analyzeFacePhoto.fulfilled.match(res)) {
      await dispatch(fetchRecommendations(res.payload.id));
    }
  };

  const handleSelectReference = (style) => {
    if (tryOnLoadingName) return;
    setSelectedStyleName(style.name);
    setTryOnError("");
    setTryOnImage("");
    setTryOnStyleName("");
  };

  const handleGenerateHairstyle = async () => {
    const style = REFERENCE_HAIRSTYLES.find((item) => item.name === selectedStyleName);
    if (!style) {
      setTryOnError("Choose a reference hairstyle first, then click Generate Your Hairstyle.");
      return;
    }
    if (tryOnLoadingName) return;
    if (!selectedFile) {
      setTryOnError("Upload your portrait first, then click Generate Your Hairstyle.");
      return;
    }
    setTryOnError("");
    setTryOnImage("");
    setTryOnLoadingName(style.name);
    try {
      const referenceBlob = await (await fetch(style.src)).blob();
      const referenceFile = new File([referenceBlob], "reference-hairstyle.jpg", {
        type: referenceBlob.type || "image/jpeg",
      });
      const formData = new FormData();
      formData.append("person_image", selectedFile);
      formData.append("hairstyle_image", referenceFile);
      const { data } = await axiosClient.post("/previews/gemini-tryon", formData, {
        headers: { "Content-Type": "multipart/form-data" },
        timeout: 180000,
      });
      setTryOnImage(data.image_data_url);
      setTryOnStyleName(style.name);
    } catch (err) {
      setTryOnError(extractErrorMessage(err, "Gemini virtual try-on failed. Please try again."));
    } finally {
      setTryOnLoadingName("");
    }
  };

  const handleDeleteRecord = async (id) => {
    setLocalError("");
    try {
      await axiosClient.delete(`/face-analysis/${id}`);
      dispatch(fetchAnalysisHistory());
      if (currentAnalysis?.id === id) {
        dispatch(setCurrentAnalysis(null));
      }
    } catch (err) {
      setLocalError(extractErrorMessage(err, "Could not delete face analysis record."));
    }
  };

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6">
      <div className="mb-8 flex flex-wrap items-end justify-between gap-4">
        <div>
          
          <h1 className="font-display text-3xl font-semibold text-obsidian">AI Face Shape Studio</h1>
        </div>
        {currentAnalysis && (
          <button
            onClick={() => {
              dispatch(fetchRecommendations(currentAnalysis.id));
              navigate("/styles");
            }}
            className="btn-gold"
          >
            <Sparkles className="h-4 w-4" /> View Recommended Hairstyles →
          </button>
        )}
      </div>

      <div className="grid gap-8 lg:grid-cols-12">
        {/* Upload & Capture Panel */}
        <form onSubmit={handleAnalyze} className="card-luxury space-y-5 p-6 lg:col-span-5">
          <div className="flex items-center justify-between">
            <h2 className="font-display text-xl font-medium">Upload Front-Facing Photo</h2>
            <button
              type="button"
              onClick={cameraActive ? capturePhoto : startCamera}
              className="btn-dark px-3 py-1.5 text-xs"
            >
              <Camera className="h-3.5 w-3.5 text-gold" />
              {cameraActive ? "Capture Frame" : "Use Camera"}
            </button>
          </div>

          {cameraActive ? (
            <video
              ref={videoRef}
              autoPlay
              playsInline
              className="aspect-[3/4] w-full rounded-xl bg-obsidian object-cover"
            />
          ) : (
            <label className="relative flex aspect-[4/3] cursor-pointer flex-col items-center justify-center overflow-hidden rounded-xl border-2 border-dashed border-neutral-300 bg-ivory transition hover:border-gold">
              {previewSrc ? (
                <img src={previewSrc} alt="Selected face" className="h-full w-full object-cover" />
              ) : (
                <div className="p-6 text-center">
                  <Upload className="mx-auto h-8 w-8 text-gold-dark" />
                  <p className="mt-2 text-sm font-medium text-obsidian">
                    Click to upload portrait (JPEG / PNG / WEBP)
                  </p>
                  <p className="mt-1 text-xs text-neutral-500">
                    Well-lit, looking straight ahead, hair off the forehead
                  </p>
                </div>
              )}
              {analyzing && (
                <div className="absolute inset-0 flex flex-col items-center justify-center bg-obsidian/80 text-white">
                  <div className="h-12 w-12 animate-spin rounded-full border-4 border-gold border-t-transparent" />
                  <p className="mt-3 text-sm font-semibold text-gold">
                    Mapping 468 Facial Landmarks...
                  </p>
                </div>
              )}
              <input
                type="file"
                accept="image/jpeg,image/png,image/webp"
                className="hidden"
                onChange={(e) => handleFileChange(e.target.files?.[0])}
              />
            </label>
          )}

          <div>
            <label className="mb-1 block text-xs font-semibold uppercase text-neutral-600">
              Hair Texture (Optional Refinement)
            </label>
            <select
              value={hairType}
              onChange={(e) => setHairType(e.target.value)}
              className="input-luxury"
            >
              <option value="straight">Straight</option>
              <option value="wavy">Wavy</option>
              <option value="curly">Curly</option>
              <option value="coily">Coily</option>
            </select>
          </div>

          <label className="flex items-start gap-2.5 rounded-xl border border-neutral-200 bg-ivory p-3.5 text-xs text-neutral-700">
            <input
              type="checkbox"
              checked={consentGiven}
              onChange={(e) => setConsentGiven(e.target.checked)}
              className="mt-0.5 accent-gold"
            />
            <span>
              I give explicit consent for TRIMORA to securely process my portrait for AI face
              shape analysis and virtual hairstyle previews. I can delete my photos anytime.
            </span>
          </label>

          {(error || localError) && (
            <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
              {localError || error}
            </div>
          )}

          <button
            type="submit"
            disabled={!selectedFile || !consentGiven || analyzing}
            className="btn-gold w-full"
          >
            {analyzing ? "Analyzing Facial Geometry..." : "Analyze Face & Recommend Styles"}
          </button>
        </form>

        {/* Reference Hairstyles */}
        <div className="card-luxury p-6 lg:col-span-5">
          <h3 className="font-display text-lg font-medium text-obsidian">Reference Hairstyles</h3>
          <p className="mt-1 text-sm text-neutral-500">
            Upload your portrait above, choose a reference hairstyle, then click Generate Your
            Hairstyle.
          </p>
          {tryOnError && (
            <div className="mt-3 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
              {tryOnError}
            </div>
          )}
          <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-3">
            {REFERENCE_HAIRSTYLES.map((style) => {
              const isSelected = selectedStyleName === style.name;
              return (
                <figure key={style.name}>
                  <button
                    type="button"
                    onClick={() => handleSelectReference(style)}
                    disabled={Boolean(tryOnLoadingName)}
                    className="group block w-full cursor-pointer disabled:cursor-wait"
                    title={`Select ${style.name}`}
                  >
                    <img
                      src={style.src}
                      alt={style.name}
                      className={`aspect-[4/3] w-full rounded-lg object-cover transition group-hover:ring-2 group-hover:ring-gold ${
                        isSelected ? "ring-2 ring-gold ring-offset-2" : ""
                      }`}
                    />
                    <span
                      className={`mt-1.5 block text-center text-xs font-medium ${
                        isSelected ? "font-semibold text-gold-dark" : "text-neutral-700"
                      }`}
                    >
                      {isSelected ? `${style.name} — Selected` : style.name}
                    </span>
                  </button>
                </figure>
              );
            })}
          </div>

          <button
            type="button"
            onClick={handleGenerateHairstyle}
            disabled={!selectedStyleName || Boolean(tryOnLoadingName)}
            className="btn-gold mt-5 w-full"
          >
            {tryOnLoadingName ? (
              <span className="inline-flex items-center gap-2">
                <span className="h-4 w-4 animate-spin rounded-full border-2 border-obsidian/30 border-t-obsidian" />
                Generating your hairstyle...
              </span>
            ) : (
              "Generate Your Hairstyle"
            )}
          </button>

          <div className="mt-5 rounded-xl border border-neutral-200 bg-neutral-50 p-4">
            {tryOnLoadingName ? (
              <div className="flex flex-col items-center justify-center py-10 text-center">
                <div className="h-10 w-10 animate-spin rounded-full border-4 border-neutral-300 border-t-gold" />
                <p className="mt-3 text-sm font-medium text-neutral-700">
                  Generating your hairstyle... Gemini is blending {tryOnLoadingName} onto your
                  photo.
                </p>
              </div>
            ) : tryOnImage ? (
              <div>
                <p className="text-center text-sm font-semibold text-obsidian">
                  Generated Hairstyle — {tryOnStyleName}
                </p>
                <img
                  src={tryOnImage}
                  alt={`Generated hairstyle with ${tryOnStyleName}`}
                  className="mt-3 max-h-[560px] w-full rounded-lg bg-neutral-100 object-contain"
                />
              </div>
            ) : (
              <p className="py-8 text-center text-sm text-neutral-500">
                Your generated hairstyle will appear here separately once you click Generate Your
                Hairstyle.
              </p>
            )}
          </div>
        </div>

        {/* Results & History */}
        <div className="space-y-6 lg:col-span-7">
          {currentAnalysis ? (
            <div className="card-dark p-6">
              <div className="flex flex-wrap items-center justify-between gap-4 border-b border-neutral-800 pb-4">
                <div>
                  <span className="text-xs uppercase tracking-widest text-gold">
                    Detected Face Shape
                  </span>
                  <h2 className="font-display text-3xl font-medium capitalize text-white">
                    {currentAnalysis.detected_face_shape}
                  </h2>
                </div>
                <div className="rounded-xl border border-gold/40 bg-gold/10 px-4 py-2 text-right">
                  <p className="text-[11px] uppercase text-gold">Confidence</p>
                  <p className="text-xl font-bold text-white">
                    {(Number(currentAnalysis.confidence_score) * 100).toFixed(1)}%
                  </p>
                </div>
              </div>

              <div className="mt-5 grid gap-4 sm:grid-cols-3">
                <div className="rounded-xl bg-obsidian/80 p-4">
                  <p className="text-xs text-neutral-400">Length / Width Ratio</p>
                  <p className="mt-1 text-lg font-semibold text-gold">
                    {currentAnalysis.facial_proportions?.length_to_width_ratio}
                  </p>
                </div>
                <div className="rounded-xl bg-obsidian/80 p-4">
                  <p className="text-xs text-neutral-400">Jawline Angle</p>
                  <p className="mt-1 text-lg font-semibold text-gold">
                    {currentAnalysis.facial_proportions?.jaw_chin_angle_deg}°
                  </p>
                </div>
                <div className="rounded-xl bg-obsidian/80 p-4">
                  <p className="text-xs text-neutral-400">Hair Profile</p>
                  <p className="mt-1 text-lg font-semibold capitalize text-gold">
                    {currentAnalysis.hair_characteristics?.hair_type} •{" "}
                    {currentAnalysis.hair_characteristics?.density}
                  </p>
                </div>
              </div>

              <div className="mt-5 flex flex-wrap gap-3">
                <button
                  onClick={() => {
                    dispatch(fetchRecommendations(currentAnalysis.id));
                    navigate("/styles");
                  }}
                  className="btn-gold"
                >
                  <CheckCircle2 className="h-4 w-4" /> Explore AI Hairstyle Picks
                </button>
                <button onClick={() => navigate("/preview")} className="btn-outline-gold">
                  Try Virtual Preview
                </button>
              </div>
            </div>
          ) : (
            <div className="card-luxury p-8 text-center text-neutral-500">
              Upload a front-facing photo to view your facial proportion metrics and personalized
              recommendations.
            </div>
          )}

          {/* Analysis History */}
          <div className="card-luxury p-6">
            <h3 className="font-display text-lg font-medium text-obsidian">
              Saved Face Analysis History
            </h3>
            <div className="mt-4 space-y-3">
              {history.length === 0 && (
                <p className="text-sm text-neutral-500">No previous scans stored yet.</p>
              )}
              {history.map((item) => (
                <div
                  key={item.id}
                  className="flex items-center justify-between gap-4 rounded-xl border border-neutral-200 p-3"
                >
                  <button
                    type="button"
                    onClick={() => {
                      dispatch(setCurrentAnalysis(item));
                      dispatch(fetchRecommendations(item.id));
                    }}
                    className="flex items-center gap-3 text-left"
                  >
                    <img
                      src={resolveMediaUrl(item.image_url)}
                      alt="Face scan"
                      className="h-12 w-12 rounded-lg object-cover"
                    />
                    <div>
                      <p className="text-sm font-semibold capitalize text-obsidian">
                        {item.detected_face_shape} Face •{" "}
                        {(Number(item.confidence_score) * 100).toFixed(0)}%
                      </p>
                      <p className="text-xs text-neutral-500">
                        {new Date(item.created_at).toLocaleString()}
                      </p>
                    </div>
                  </button>
                  <button
                    type="button"
                    onClick={() => handleDeleteRecord(item.id)}
                    title="Delete image & record"
                    className="rounded-lg p-2 text-neutral-400 transition hover:bg-red-50 hover:text-red-600"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
