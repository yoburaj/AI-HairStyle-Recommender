export const HAIRSTYLE_SLUG_IMAGE_URLS = {
  "classic-side-part": "/hairstyles/classic-side-part.jpg",
  "crew-cut": "/hairstyles/crew-cut.jpg",
  "layered-pompadour": "/hairstyles/layered-pompadour.jpg",
  "mid-skin-fade-crop": "/hairstyles/mid-skin-fade-crop.jpg",
  "shoulder-length-textured-flow": "/hairstyles/shoulder-length-textured-flow.jpg",
  "tapered-curly-fringe": "/hairstyles/tapered-curly-fringe.jpg",
  "textured-quiff": "/hairstyles/textured-quiff.jpg",
};

export const CATEGORY_IMAGE_URLS = {
  short: HAIRSTYLE_SLUG_IMAGE_URLS["crew-cut"],
  medium: HAIRSTYLE_SLUG_IMAGE_URLS["layered-pompadour"],
  long: HAIRSTYLE_SLUG_IMAGE_URLS["shoulder-length-textured-flow"],
  fade: HAIRSTYLE_SLUG_IMAGE_URLS["mid-skin-fade-crop"],
  modern: HAIRSTYLE_SLUG_IMAGE_URLS["textured-quiff"],
  classic: HAIRSTYLE_SLUG_IMAGE_URLS["classic-side-part"],
  trending: HAIRSTYLE_SLUG_IMAGE_URLS["tapered-curly-fringe"],
};

const DEFAULT_HAIRSTYLE_IMAGE = HAIRSTYLE_SLUG_IMAGE_URLS["classic-side-part"];

export function getHairstyleImageUrl(style) {
  const slugKey = style?.slug?.toLowerCase?.();
  if (slugKey && HAIRSTYLE_SLUG_IMAGE_URLS[slugKey]) {
    return HAIRSTYLE_SLUG_IMAGE_URLS[slugKey];
  }

  const categoryKey = style?.category?.toLowerCase?.();
  const categoryFallback = CATEGORY_IMAGE_URLS[categoryKey] || DEFAULT_HAIRSTYLE_IMAGE;
  const rawUrl = style?.image_url?.trim();

  if (!rawUrl || rawUrl.includes("smartbarber-assets.s3") || rawUrl.includes("images.pexels.com")) {
    return categoryFallback;
  }
  return rawUrl;
}

export function handleHairstyleImageError(event, style) {
  const slugKey = style?.slug?.toLowerCase?.();
  const categoryKey = style?.category?.toLowerCase?.();
  const fallback =
    (slugKey && HAIRSTYLE_SLUG_IMAGE_URLS[slugKey]) ||
    CATEGORY_IMAGE_URLS[categoryKey] ||
    DEFAULT_HAIRSTYLE_IMAGE;
  if (!event.currentTarget.src.endsWith(fallback)) {
    event.currentTarget.src = fallback;
  }
}
