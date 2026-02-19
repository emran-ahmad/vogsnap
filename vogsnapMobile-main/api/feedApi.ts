// api/feedApi.ts
import axios from "axios";

const uid = "6828d6c69dc1c4c9e205cd4a"; // your test user ID
const API_URL = `http://172.16.144.191:8000/api/recommendations/${uid}`;
const BASE_IMAGE_URL = "http://172.16.144.191:8001";

export const getProducts = async (page: number) => {
  const response = await axios.get(API_URL, { params: { page } });
  const products = response.data.products.map((product: any, index: number) => ({
    id: product._id?.toString() || `${page}-${index}`,
    user: product.brand_name || "Unknown",
    caption: product.title || "",
    music: product.product_category || "Unknown",
    likes: (product.likes || 0).toString(),
    comments: (product.comments || 0).toString(),
    bookmarks: (product.addToCart || 0).toString(),
    shares: (product.shares || 0).toString(),
    local_images: (product.local_images || []).map((imgPath: string) => {
      if (/^https?:\/\//.test(imgPath)) {
        return imgPath.replace(/localhost/g, "172.16.144.191");
      }
      return `${BASE_IMAGE_URL}/${imgPath}`.replace(/([^:]\/)\/+/g, "$1");
    }),
    pricing: product.pricing
      ? {
          regular_price:
            product.pricing.sale_price ?? product.pricing.regular_price,
          currency: product.pricing.currency,
        }
      : undefined,
  }));

  return products;
};
