// app/screens/SearchScreen.tsx

import MaterialIcons from "@expo/vector-icons/MaterialIcons";
import axios from "axios";
import * as ImageManipulator from "expo-image-manipulator";
import * as ImagePicker from "expo-image-picker";
import { useRouter } from "expo-router"; // ← changed
import React, { useState } from "react";
import {
    ActivityIndicator,
    Dimensions,
    Image,
    Platform,
    ScrollView,
    Text,
    TextInput,
    TouchableOpacity,
    View,
} from "react-native";
import { styles } from "../../styles/SearchScreen.styles";

const { width } = Dimensions.get("window");
const BACKEND_URL = "http://172.16.144.191:8000/api/search";
const BASE_IMAGE_URL = "http://172.16.144.191:8001";

interface Product {
  _id: string;
  title: string;
  brand_name: string;
  likes: number;
  addToCart: number;
  shares: number;
  local_images: string[];
  product_category: string;
  pricing?: {
    regular_price?: number;
    currency?: string;
  };
}

const normalizeProduct = (product: any): Product => {
  const idStr: string =
    typeof product._id === "string"
      ? product._id
      : product._id?.$oid
      ? product._id.$oid
      : String(product._id);

  const imgs = Array.isArray(product.local_images) ? product.local_images : [];
  const local_images = imgs.map((img: string) => {
    const parts = img.split("images_storage/");
    const rel = parts.length > 1 ? parts[1] : img;
    const clean = rel.replace(/^\//, "");
    return `${BASE_IMAGE_URL}/${clean}`.replace(/localhost/g, "172.16.144.191");
  });

  return {
    ...product,
    _id: idStr,
    local_images,
  };
};

const SearchScreen: React.FC = () => {
  const router = useRouter();                                           // ← added
  const [searchQuery, setSearchQuery] = useState<string>("");
  const [imageSearchUri, setImageSearchUri] = useState<string | null>(null);
  const [searchResults, setSearchResults] = useState<Product[]>([]);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string>("");

  const clearSearch = (): void => {
    setSearchQuery("");
    setImageSearchUri(null);
    setSearchResults([]);
    setError("");
  };

  const fetchFilteredProducts = async (): Promise<void> => {
    if (!searchQuery.trim()) return;
    setImageSearchUri(null);
    setLoading(true);
    setError("");
    try {
      const form = new FormData();
      form.append("text", searchQuery);
      const res = await axios.post<{ results: any[] }>(BACKEND_URL, form, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      const arr = Array.isArray(res.data.results) ? res.data.results : [];
      setSearchResults(arr.map(normalizeProduct));
    } catch {
      setError("Failed to fetch results. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const fetchImageSearchResults = async (uri: string): Promise<void> => {
    setLoading(true);
    setError("");
    setImageSearchUri(uri);
    setSearchQuery("");
    try {
      const form = new FormData();
      if (Platform.OS === "web") {
        const resp = await fetch(uri);
        const blob = await resp.blob();
        form.append("image", new File([blob], "img.jpg", { type: blob.type }) as any);
      } else {
        form.append("image", {
          uri,
          type: "image/jpeg",
          name: "img.jpg",
        } as any);
      }
      const res = await axios.post<{ results: any[] }>(BACKEND_URL, form, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      const arr = Array.isArray(res.data.results) ? res.data.results : [];
      setSearchResults(arr.map(normalizeProduct));
    } catch {
      setError("Image search failed. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const handlePickImage = async (): Promise<void> => {
    try {
      const result = await ImagePicker.launchImageLibraryAsync({
        mediaTypes: "images",
        allowsEditing: false,
        quality: 1,
      });
      if (!result.canceled && result.assets.length) {
        const asset = result.assets[0];
        const man = await ImageManipulator.manipulateAsync(
          asset.uri,
          [{ resize: { width: 512 } }],
          { compress: 0.7, format: ImageManipulator.SaveFormat.JPEG }
        );
        await fetchImageSearchResults(man.uri);
      }
    } catch {
      setError("Failed to pick image.");
    }
  };

  // When "More" is pressed, navigate to /search_results with either `text` or `imageUri` in params
  const handleMorePress = (): void => {
    if (imageSearchUri) {
      router.push({
        pathname: "/screens/SearchResultsScreen",
        params: { imageUri: encodeURIComponent(imageSearchUri) },
      });
    } else if (searchQuery.trim()) {
      router.push({
        pathname: "/screens/SearchResultsScreen",
        params: { text: encodeURIComponent(searchQuery.trim()) },
      });
    }
  };

  const renderProductSection = (title: string, data: Product[]) => (
    <View style={styles.section}>
      <Text style={styles.sectionTitle}>{title}</Text>
      <ScrollView
        horizontal
        showsHorizontalScrollIndicator={false}
        contentContainerStyle={styles.productRow}
      >
        {data.slice(0, 4).map((item) => (
          <TouchableOpacity
            key={item._id}
            style={styles.card}
            onPress={() =>
              router.push(`/screens/ProductDetailsScreen?id=${item._id}`)
            }
          >
            <Image
              source={{ uri: item.local_images[0] }}
              style={styles.cardImage}
            />
            <Text style={styles.cardTitle}>{item.title}</Text>
          </TouchableOpacity>
        ))}
        {/* Updated "More" button */}
        <TouchableOpacity style={styles.moreCard} onPress={handleMorePress}>
          <Text style={styles.moreText}>More</Text>
        </TouchableOpacity>
      </ScrollView>
    </View>
  );

  return (
    <View style={styles.container}>
      {/* Loading overlay */}
      {loading && (
        <View style={styles.loaderOverlay}>
          <ActivityIndicator size="large" color="#fff" />
        </View>
      )}

      {/* App title */}
      <Text style={styles.headerTitle}>VogSnap</Text>

      {/* Search bar */}
      <View style={styles.searchContainer}>
        <MaterialIcons name="search" size={20} color="#9AA0A6" />
        <TextInput
          style={styles.searchInput}
          placeholder="Search"
          placeholderTextColor="#9AA0A6"
          value={searchQuery}
          onChangeText={setSearchQuery}
          onSubmitEditing={fetchFilteredProducts}
          returnKeyType="search"
        />
        <TouchableOpacity onPress={handlePickImage} style={styles.cameraWrapper}>
          <MaterialIcons name="photo-camera" size={20} color="#9AA0A6" />
        </TouchableOpacity>
      </View>

      {/* Preview of search (text or image) */}
      {imageSearchUri ? (
        <View style={styles.imagePreviewContainer}>
          <Image source={{ uri: imageSearchUri }} style={styles.imagePreview} />
          <TouchableOpacity onPress={clearSearch} style={styles.clearButton}>
            <MaterialIcons name="close" size={24} color="#fff" />
          </TouchableOpacity>
        </View>
      ) : searchQuery.trim() !== "" ? (
        <View style={styles.textPreviewContainer}>
          <Text style={styles.searchPreviewText}>{searchQuery}</Text>
          <TouchableOpacity onPress={clearSearch} style={styles.clearButton}>
            <MaterialIcons name="close" size={24} color="#fff" />
          </TouchableOpacity>
        </View>
      ) : null}

      {/* Error message */}
      {error !== "" && <Text style={styles.errorText}>{error}</Text>}

      {/* Results or no-results */}
      {searchResults.length > 0 ? (
        renderProductSection(imageSearchUri ? "" : searchQuery, searchResults)
      ) : (
        !loading && (
          <Text style={styles.noResultsText}>
            {imageSearchUri
              ? "No image results"
              : "Type text or pick an image to search"}
          </Text>
        )
      )}
    </View>
  );
};

export default SearchScreen;
