// components/BrandProfile.tsx
import { Ionicons } from "@expo/vector-icons";
import { useLocalSearchParams, useRouter } from "expo-router";
import React, { useEffect, useState } from "react";
import {
    ActivityIndicator,
    Alert,
    FlatList,
    Image,
    Linking,
    Text,
    TouchableOpacity,
    View,
} from "react-native";
import Modal from "react-native-modal"; // ← Add this
import { WebView } from "react-native-webview"; // ← Add this
import { useAuth } from "../../contexts/AuthContext";
import { styles } from "../../styles/BrandProfile.styles";

interface BrandType {
  _id: string;
  name: string;    // this is your brand_name
  url: string;
}

interface ProductType {
  id: string;
  _id: string;
  title: string;
  brand_name: string;      // ensure backend sends this
  pricing: {
    regular_price: number;
    sale_price: number;
    currency: string;
  };
  local_images: string[];
}

export default function BrandProfile() {
  const { user, token } = useAuth();
  const isLoggedIn = !!user && !!token;
  const params = useLocalSearchParams();
  const brand: BrandType = JSON.parse(params.brand as string);
  const router = useRouter();

  const [products, setProducts] = useState<ProductType[]>([]);
  const [loadingProducts, setLoadingProducts] = useState(true);
  const [isFollowed, setIsFollowed] = useState(false);
  const [loadingFollow, setLoadingFollow] = useState(false);

  // New state for Stores modal
  const [showMap, setShowMap] = useState(false);

  // 1. Fetch the brand’s products
  useEffect(() => {
    fetch(
      `http://172.16.144.191:8000/api/products/brand/${encodeURIComponent(
        brand.name
      )}?page=1&limit=100`
    )
      .then((res) => res.json())
      .then((data) => setProducts(Array.isArray(data) ? data : []))
      .catch((err) => console.error("Error fetching products:", err))
      .finally(() => setLoadingProducts(false));
  }, [brand.name]);

  // 2. Fetch initial follow status (using brand_name)
  useEffect(() => {
    if (!isLoggedIn) return setIsFollowed(false);

    fetch(
      `http://172.16.144.191:8000/api/customers/${user._id}/is-following/${encodeURIComponent(
        brand.name
      )}`,
      {
        headers: { Authorization: `Bearer ${token}` },
      }
    )
      .then((res) => {
        if (!res.ok) throw new Error("not following");
        return res.json();
      })
      .then((data: { isFollowing: boolean }) => setIsFollowed(data.isFollowing))
      .catch(() => setIsFollowed(false));
  }, [isLoggedIn, user?._id, token, brand.name]);

  // 3. Follow / Unfollow handler
  const handleFollowPress = async () => {
    if (!isLoggedIn) {
      router.push("/screens/signInScreen");
      return;
    }
    setLoadingFollow(true);

    try {
      const path = isFollowed ? "unfollow" : "follow";
      const res = await fetch(
        `http://172.16.144.191:8000/api/customers/${user._id}/${path}/${encodeURIComponent(
          brand.name
        )}`,
        {
          method: isFollowed ? "DELETE" : "POST",
          headers: { Authorization: `Bearer ${token}` },
        }
      );
      if (!res.ok) throw new Error("Failed to update follow status");

      setIsFollowed((prev) => !prev);
      Alert.alert(
        isFollowed ? "Unfollowed" : "Followed",
        `${isFollowed ? "You unfollowed" : "You followed"} ${brand.name}!`
      );
    } catch (err) {
      console.error("Follow error:", err);
      Alert.alert("Error", "Could not update follow status.");
    } finally {
      setLoadingFollow(false);
    }
  };

  // 4. Render each product card
  const renderProduct = ({ item }: { item: ProductType }) => {
    const rawPath = item.local_images?.[0] || "";
    const relativePath = rawPath.split("/").slice(-2).join("/");
    const imageUrl = rawPath
      ? `http://172.16.144.191:8001/${relativePath}`
      : null;

    return (
      <TouchableOpacity
        onPress={() =>
          router.push(`/screens/ProductDetailsScreen?id=${item.id}`)
        }
        style={styles.productCard}
      >
        {imageUrl ? (
          <Image
            source={{ uri: imageUrl }}
            style={styles.productImage}
            resizeMode="cover"
          />
        ) : (
          <View style={styles.productImagePlaceholder} />
        )}
        <View style={styles.productInfo}>
          <Text style={styles.productName}>{item.title}</Text>
        </View>
      </TouchableOpacity>
    );
  };

  // Handler for Stores button
  const handleStorePress = () => {
    setShowMap(true);
  };

  return (
    <View style={styles.container}>
      {/* Back button */}
      <TouchableOpacity style={styles.backButton} onPress={() => router.back()}>
        <Ionicons name="arrow-back" size={24} color="white" />
      </TouchableOpacity>

      {/* Header */}
      <View style={styles.header}>
        <View style={styles.avatar}>
          <Text style={styles.avatarLetter}>
            {brand.name.charAt(0).toUpperCase()}
          </Text>
        </View>

        <View style={styles.profileInfo}>
          <View style={styles.nameRow}>
            <Text style={styles.brandName}>{brand.name}</Text>

            {/* Follow/Following button */}
            <TouchableOpacity
              onPress={handleFollowPress}
              disabled={loadingFollow}
            >
              <Ionicons
                style={styles.followButton}
                name={
                  isFollowed
                    ? "checkmark-done-circle-sharp"
                    : "add-circle-sharp"
                }
                size={20}
                color={isFollowed ? "white" : "#90EE90"}
              />
            </TouchableOpacity>
          </View>

          <TouchableOpacity onPress={() => Linking.openURL(brand.url)}>
            <Text style={styles.website}>{brand.url}</Text>
          </TouchableOpacity>

          <Text style={styles.followersLabel}>Followers</Text>
          <Text style={styles.followersCount}>9889</Text>
        </View>

        {/* Stores button with new handler */}
        <TouchableOpacity
          style={styles.storeButton}
          onPress={handleStorePress}
        >
          <Ionicons name="storefront-outline" size={24} color="white" />
          <Text style={styles.storeText}>Stores</Text>
        </TouchableOpacity>
      </View>

      {/* Products List */}
      {loadingProducts ? (
        <ActivityIndicator size="large" color="gray" style={{ flex: 1 }} />
      ) : products.length === 0 ? (
        <Text style={{ marginTop: 30, textAlign: "center", color: "gray" }}>
          No products found.
        </Text>
      ) : (
        <FlatList
          data={products}
          numColumns={2}
          renderItem={renderProduct}
          keyExtractor={(i, idx) => `${i._id}-${idx}`}
          contentContainerStyle={styles.productList}
          showsVerticalScrollIndicator={false}
        />
      )}

      {/* Map Modal */}
      <Modal
        isVisible={showMap}
        onBackdropPress={() => setShowMap(false)}
        style={{ margin: 0, justifyContent: "center" }}
      >
        <View
          style={{
            flex: 0.8,
            backgroundColor: "white",
            borderRadius: 12,
            overflow: "hidden",
          }}
        >
          <TouchableOpacity
            onPress={() => setShowMap(false)}
            style={{ padding: 12, backgroundColor: "#000" }}
          >
            <Text style={{ color: "white", textAlign: "center" }}>Close</Text>
          </TouchableOpacity>
          <WebView
            source={{
              uri: `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(
                brand.name + " store"
              )}`,
            }}
            style={{ flex: 1 }}
          />
        </View>
      </Modal>
    </View>
  );
}
