/**
 * apps/mobile/api/feedApi.ts
 * ~~~~~~~~~~~~~~~~~~~~~~~~~~~
 * Product feed + recommendations API calls.
 *
 * All URLs and image host values come from environment config.
 * No IPs or literals hardcoded here.
 */

import api from '@/config/apiClient';
import { IMAGE_HOST } from '@/config/env';

// ── Types ─────────────────────────────────────────────────────────────────────

export interface FeedProduct {
  id: string;
  user: string;          // brand name
  caption: string;       // product title
  music: string;         // product category (used as a "topic" label)
  likes: string;
  comments: string;
  bookmarks: string;
  shares: string;
  local_images: string[];
  pricing?: {
    regular_price: number;
    currency: string;
  };
}

// ── Helpers ───────────────────────────────────────────────────────────────────

function normaliseImageUrl(imgPath: string): string {
  if (/^https?:\/\//i.test(imgPath)) return imgPath;
  const clean = imgPath.replace(/^\/+/, '');
  return `${IMAGE_HOST}/${clean}`;
}

function mapProduct(product: any, fallbackIndex: number, page: number): FeedProduct {
  return {
    id: product._id?.toString() ?? `${page}-${fallbackIndex}`,
    user: product.brand_name ?? 'Unknown',
    caption: product.title ?? '',
    music: product.product_category ?? 'Fashion',
    likes: String(product.likes ?? 0),
    comments: String(product.comments ?? 0),
    bookmarks: String(product.addToCart ?? 0),
    shares: String(product.shares ?? 0),
    local_images: (product.local_images ?? []).map(normaliseImageUrl),
    pricing: product.pricing
      ? {
          regular_price: product.pricing.sale_price ?? product.pricing.regular_price,
          currency: product.pricing.currency ?? 'PKR',
        }
      : undefined,
  };
}

// ── API calls ─────────────────────────────────────────────────────────────────

/**
 * Fetch personalised product recommendations for a user.
 * Falls back to the general product feed if user ID is unknown.
 */
export async function getRecommendations(uid: string, page: number): Promise<FeedProduct[]> {
  const { data } = await api.get(`/api/recommendations/${uid}`, { params: { page } });
  return (data.products ?? []).map((p: any, i: number) => mapProduct(p, i, page));
}

/**
 * Fetch the general product feed (newest first).
 */
export async function getProducts(page: number, limit = 10): Promise<FeedProduct[]> {
  const { data } = await api.get('/api/products', { params: { page, limit } });
  const items = Array.isArray(data) ? data : (data.data ?? data.products ?? []);
  return items.map((p: any, i: number) => mapProduct(p, i, page));
}

/**
 * Visual/text search – send image blob and/or text query.
 */
export async function searchProducts(params: {
  text?: string;
  imageFile?: { uri: string; name: string; type: string };
}): Promise<FeedProduct[]> {
  const form = new FormData();
  if (params.text) form.append('text', params.text);
  if (params.imageFile) {
    form.append('image', {
      uri: params.imageFile.uri,
      name: params.imageFile.name,
      type: params.imageFile.type,
    } as any);
  }
  const { data } = await api.post('/api/search', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return (data.results ?? []).map((p: any, i: number) => mapProduct(p, i, 1));
}
