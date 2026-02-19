// app/screens/ProductDetailsScreen.tsx
import { Ionicons } from "@expo/vector-icons";
import { useLocalSearchParams, useRouter } from "expo-router";
import React, { useEffect, useState } from "react";
import {
    ActivityIndicator,
    Alert,
    Dimensions,
    Image,
    ScrollView,
    Text,
    TouchableOpacity,
    View,
} from "react-native";
import { useAuth } from "../../contexts/AuthContext";
import { styles } from "../../styles/ProductDetailsScreen.styles";

interface Product {
  _id: string;
  user: string;
  brand_name: string;
  title: string;
  caption: string;
  description: string;
  music: string;
  likes: string;          // number of likes as string
  comments: string;
  bookmarks: string;
  shares: string;
  local_images: string[];
  pricing?: {
    sale_price?: number;
    currency?: string;
  };
  availability?: {
    status?: string;
    sizes?: {
      size: string;
      stock_status: string;
    }[];
  };
}

const BASE_IMAGE_URL = "http://172.16.144.191:8001";
const { width } = Dimensions.get("window");
const IMAGE_HEIGHT = width;

// match HomeScreen
const LIKE_API = "http://172.16.144.191:8000/api/customers/likes";
const GET_LIKES_API = (uid: string) =>
  `http://172.16.144.191:8000/api/customers/${uid}/likes`;

const ProductDetailsScreen: React.FC = () => {
  const { id } = useLocalSearchParams<{ id: string }>();
  const router = useRouter();
  const { user, token } = useAuth();
  const uid = user?._id;

  const [product, setProduct] = useState<Product | null>(null);
  const [loading, setLoading] = useState(true);
  const [selectedSize, setSelectedSize] = useState<string | null>(null);
  const [isAddedToCart, setIsAddedToCart] = useState(false);

  // —— NEW: like state —— 
  const [isLiked, setIsLiked] = useState(false);
  // flag so we only load the initial like status once
  const [initialLikeLoaded, setInitialLikeLoaded] = useState(false);

  // Fetch product data
  useEffect(() => {
    const fetchProduct = async () => {
      try {
        const response = await fetch(`http://172.16.144.191:8000/api/product/${id}`);
        if (!response.ok) throw new Error("Failed to fetch product");
        const data = await response.json();
        setProduct(data);
      } catch (error) {
        console.error("Product fetch error:", error);
        Alert.alert("Error", "Could not load product details.");
      } finally {
        setLoading(false);
      }
    };
    fetchProduct();
  }, [id]);

  // —— UPDATED: load initial like status just once —— 
  useEffect(() => {
    if (!uid || !product?._id || initialLikeLoaded) return;

    (async () => {
      try {
        const res = await fetch(GET_LIKES_API(uid));
        if (!res.ok) throw new Error("Failed to fetch likes");
        const body = await res.json();
        const likedIds: string[] = body.products.map((p: any) => p.id);
        setIsLiked(likedIds.includes(product._id));
      } catch (err) {
        console.error("Fetch likes error:", err);
      } finally {
        setInitialLikeLoaded(true);
      }
    })();
  }, [uid, product, initialLikeLoaded]);

  const getImageUrl = (localPath: string) => {
    const parts = localPath.split("/images_storage/");
    return parts.length === 2
      ? `${BASE_IMAGE_URL}/${parts[1]}`
      : "https://via.placeholder.com/300";
  };

  const handleSizePress = (size: string) => setSelectedSize(size);

  // —— UPDATED: handle heart (like) press using the same endpoint —— 
  const handleLikePress = async () => {
    if (!uid || !token || !product?._id) {
      Alert.alert("Login Required", "Please sign in to like products.");
      router.replace("/screens/signInScreen");
      return;
    }

    // if already liked, just unlike locally (no API for unlike)
    if (isLiked) {
      setIsLiked(false);
      setProduct((prev) =>
        prev
          ? {
              ...prev,
              likes: (parseInt(prev.likes, 10) - 1).toString(),
            }
          : prev
      );
      return;
    }

    // otherwise POST to /likes
    try {
      const res = await fetch(LIKE_API, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          uid,
          productId: product._id,
        }),
      });

      // treat 400 (already liked) as success
      if (!res.ok && res.status !== 400) {
        throw new Error("Failed to update like");
      }

      setIsLiked(true);
      setProduct((prev) =>
        prev
          ? {
              ...prev,
              likes: (parseInt(prev.likes, 10) + 1).toString(),
            }
          : prev
      );
    } catch (err) {
      console.error("Like error:", err);
      Alert.alert("Error", "Could not update like status. Please try again.");
    }
  };

  const handleAddToCart = async () => {
    if (!uid || !token) {
      Alert.alert("Login Required", "Please sign in to add items to your cart.");
      router.replace("/screens/signInScreen");
      return;
    }
    if (!product?._id) return;

    if (product.availability?.sizes?.length && !selectedSize) {
      return Alert.alert("Select Size", "Please choose a size before adding to cart.");
    }

    try {
      const payload: any = {
        uid,
        product_id: product._id,
      };
      if (selectedSize) payload.size = selectedSize;

      const res = await fetch("http://172.16.144.191:8000/api/customers/cart", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify(payload),
      });

      const body = await res.json().catch(() => ({}));
      if (res.ok) {
        setIsAddedToCart(true);
        Alert.alert("Added to Cart", "Successfully added to your cart.");
        router.back();
        return;
      }

      if (res.status === 400 && body.detail === "Product already in cart.") {
        setIsAddedToCart(true);
        Alert.alert("Already in Cart", "This product is already in your cart.");
        router.back();
        return;
      }

      throw new Error(body.detail || "Failed to add to cart");
    } catch (err: any) {
      console.error("Add to cart error:", err);
      Alert.alert("Error", err.message || "Could not add to cart. Please try again.");
    }
  };

  if (loading) {
    return (
      <View style={styles.loadingContainer}>
        <ActivityIndicator size="large" color="#000" />
      </View>
    );
  }

  if (!product) {
    return (
      <View style={styles.errorContainer}>
        <Text style={styles.errorText}>Product not found</Text>
      </View>
    );
  }

  return (
    <View style={styles.container}>
      {/* Back Button */}
      <TouchableOpacity style={styles.backButton} onPress={() => router.back()}>
        <Ionicons name="arrow-back" size={24} color="white" />
      </TouchableOpacity>

      {/* Heart Button (like) */}
      <TouchableOpacity style={styles.hearButton} onPress={handleLikePress}>
        <Ionicons
          name={isLiked ? "heart" : "heart-outline"}
          size={24}
          color={isLiked ? "red" : "white"}
        />
      </TouchableOpacity>

      <ScrollView showsVerticalScrollIndicator={false}>
        {/* Image Carousel */}
        <View style={[styles.imageContainer, { height: IMAGE_HEIGHT }]}>
          <ScrollView
            horizontal
            pagingEnabled
            showsHorizontalScrollIndicator={product.local_images.length > 1}
          >
            {(product.local_images ?? [""]).map((path, idx) => (
              <View
                key={idx}
                style={{
                  width,
                  height: IMAGE_HEIGHT,
                  justifyContent: "center",
                  alignItems: "center",
                }}
              >
                <Image
                  source={{ uri: path ? getImageUrl(path) : "https://via.placeholder.com/300" }}
                  style={{ width: "100%", height: "100%" }}
                  resizeMode="cover"
                />
              </View>
            ))}
          </ScrollView>
        </View>

        {/* Details */}
        <View style={styles.detailsContainer}>
          <View style={styles.titleRow}>
            <View>
              <Text style={styles.productTitle}>{product.title}</Text>
              <Text style={styles.category}>{product.brand_name}</Text>
            </View>
            <Text style={styles.price}>
              {product.pricing?.currency ?? ""}{" "}
              {product.pricing?.sale_price?.toFixed(2) ?? "N/A"}
            </Text>
          </View>
          <Text style={styles.description}>
            {product.description || "No description available."}
          </Text>

          {/* Size Selector */}
          {product.availability?.sizes?.length ? (
            <View style={styles.section}>
              <Text style={styles.sectionTitle}>Size</Text>
              <View style={styles.sizeRow}>
                {product.availability.sizes.map((sz) => (
                  <TouchableOpacity
                    key={sz.size}
                    style={[
                      styles.sizeButton,
                      selectedSize === sz.size && styles.selectedSizeButton,
                      sz.stock_status === "out_of_stock" && { opacity: 0.5 },
                    ]}
                    onPress={() => handleSizePress(sz.size)}
                    disabled={sz.stock_status === "out_of_stock"}
                  >
                    <Text
                      style={[
                        styles.sizeText,
                        selectedSize === sz.size && styles.selectedSizeText,
                      ]}
                    >
                      {sz.size}
                    </Text>
                  </TouchableOpacity>
                ))}
              </View>
            </View>
          ) : null}
        </View>
      </ScrollView>

      {/* Add to Cart Button */}
      <TouchableOpacity
        style={[styles.cartButton, isAddedToCart && styles.cartButtonDisabled]}
        onPress={handleAddToCart}
        disabled={isAddedToCart}
      >
        <Text style={styles.cartButtonText}>
          {isAddedToCart ? "Added to Cart" : "Add to Cart"}
        </Text>
      </TouchableOpacity>
    </View>
  );
};

export default ProductDetailsScreen;
