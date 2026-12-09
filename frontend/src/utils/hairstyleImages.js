export const CATEGORY_IMAGE_URLS = {
  short: "https://images.pexels.com/photos/7781848/pexels-photo-7781848.jpeg?auto=compress&cs=tinysrgb&w=800&h=600&fit=crop",
  medium: "https://images.pexels.com/photos/7781852/pexels-photo-7781852.jpeg?auto=compress&cs=tinysrgb&w=800&h=600&fit=crop",
  long: "https://images.pexels.com/photos/4312197/pexels-photo-4312197.jpeg?auto=compress&cs=tinysrgb&w=800&h=600&fit=crop",
  fade: "https://images.pexels.com/photos/12706272/pexels-photo-12706272.jpeg?auto=compress&cs=tinysrgb&w=800&h=600&fit=crop",
  modern: "https://images.pexels.com/photos/1453005/pexels-photo-1453005.jpeg?auto=compress&cs=tinysrgb&w=800&h=600&fit=crop",
  classic: "https://images.pexels.com/photos/7447152/pexels-photo-7447152.jpeg?auto=compress&cs=tinysrgb&w=800&h=600&fit=crop",
  trending: "https://images.pexels.com/photos/7389085/pexels-photo-7389085.jpeg?auto=compress&cs=tinysrgb&w=800&h=600&fit=crop",
};

const DEFAULT_HAIRSTYLE_IMAGE = CATEGORY_IMAGE_URLS.classic;

export function getHairstyleImageUrl(style) {
  const categoryKey = style?.category?.toLowerCase?.();
  const categoryFallback = CATEGORY_IMAGE_URLS[categoryKey] || DEFAULT_HAIRSTYLE_IMAGE;
  const rawUrl = style?.image_url?.trim();

  if (!rawUrl || rawUrl.includes("smartbarber-assets.s3")) {
    return categoryFallback;
  }
  return rawUrl;
}

export function handleHairstyleImageError(event, style) {
  const fallback =
    CATEGORY_IMAGE_URLS[style?.category?.toLowerCase?.()] || DEFAULT_HAIRSTYLE_IMAGE;
  if (event.currentTarget.src !== fallback) {
    event.currentTarget.src = fallback;
  }
}
