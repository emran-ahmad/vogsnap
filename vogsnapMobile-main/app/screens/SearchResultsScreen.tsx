// app/screens/search_results.tsx

import axios from "axios";
import { useLocalSearchParams, useRouter } from "expo-router";
import React, { useEffect, useState } from "react";
import {
    ActivityIndicator,
    Dimensions,
    FlatList,
    Image,
    StatusBar,
    Text,
    TouchableOpacity,
    View,
} from "react-native";
import { styles as exploreStyles } from "../../styles/explore.styles";
import { styles as profileStyles } from "../../styles/loggedInProfile.styles";

const BACKEND_SEARCH_URL = "http://172.16.144.191:8000/api/search";
const BASE_IMAGE_URL = "http://172.16.144.191:8001";

interface Product {
  _id: string;
  title: string;
  brand_name: string;
  local_images: string[];
  // ...add any fields you need
}

export default function SearchResultsScreen() {
  const router = useRouter();
  const { text: rawText, imageUri: rawImageUri } = useLocalSearchParams<{
    text?: string;
    imageUri?: string;
  }>();

  // Decode params
  const searchText = rawText ? decodeURIComponent(rawText) : null;
  const imageUri = rawImageUri ? decodeURIComponent(rawImageUri) : null;

  const [allResults, setAllResults] = useState<Product[]>([]);
  const [displayed, setDisplayed] = useState<Product[]>([]);
  const [page, setPage] = useState(1);
  const [hasMore, setHasMore] = useState(true);
  const [loading, setLoading] = useState(true);

  const PAGE_SIZE = 10;

  // Fetch once on mount (and when text/imageUri changes)
  useEffect(() => {
    const fetchResults = async () => {
      setLoading(true);
      try {
        const form = new FormData();
        if (searchText) {
          form.append("text", searchText);
        } else if (imageUri) {
          // Turn the base64/file‐uri back into a file for FormData
          if (imageUri.startsWith("file://") || imageUri.startsWith("http")) {
            form.append("image", {
              uri: imageUri,
              type: "image/jpeg",
              name: "img.jpg",
            } as any);
          }
        }

        const res = await axios.post<{ results: any[] }>(BACKEND_SEARCH_URL, form, {
          headers: { "Content-Type": "multipart/form-data" },
        });

        const arr = Array.isArray(res.data.results) ? res.data.results : [];
        // Normalize exactly as in SearchScreen
        const normalized = arr.map((p) => {
          const idStr: string =
            typeof p._id === "string"
              ? p._id
              : p._id?.$oid
              ? p._id.$oid
              : String(p._id);

          const imgs = Array.isArray(p.local_images) ? p.local_images : [];
          const local_images = imgs.map((img: string) => {
            const parts = img.split("images_storage/");
            const rel = parts.length > 1 ? parts[1] : img;
            const clean = rel.replace(/^\//, "");
            return `${BASE_IMAGE_URL}/${clean}`;
          });

          return {
            ...p,
            _id: idStr,
            local_images,
          } as Product;
        });

        setAllResults(normalized);
        // Show the first PAGE_SIZE items initially
        setDisplayed(normalized.slice(0, PAGE_SIZE));
        if (normalized.length <= PAGE_SIZE) {
          setHasMore(false);
        }
      } catch (err) {
        console.error("SearchResultsScreen fetch failed:", err);
      } finally {
        setLoading(false);
      }
    };

    fetchResults();
  }, [searchText, imageUri]);

  // Load more whenever `page` increments
  useEffect(() => {
    if (page === 1) return; // already loaded page 1 on mount
    const start = (page - 1) * PAGE_SIZE;
    const end = page * PAGE_SIZE;
    const nextSlice = allResults.slice(start, end);
    setDisplayed((prev) => [...prev, ...nextSlice]);
    if (end >= allResults.length) {
      setHasMore(false);
    }
  }, [page]);

  const loadMore = () => {
    if (!loading && hasMore) {
      setPage((prev) => prev + 1);
    }
  };

  const handleClose = () => {
    router.back();
  };

  const renderItem = ({ item }: { item: Product }) => {
    const imageUrl = item.local_images[0];
    return (
      <TouchableOpacity
        style={profileStyles.card}
        onPress={() =>
          router.push(`/screens/ProductDetailsScreen?id=${item._id}`)
        }
      >
        <Image source={{ uri: imageUrl }} style={profileStyles.cardImage} />
        <Text style={profileStyles.cardTitle}>{item.title}</Text>
      </TouchableOpacity>
    );
  };

  return (
    <View style={exploreStyles.container}>
      <StatusBar barStyle="light-content" />

      {/* CLOSE BUTTON */}
      <TouchableOpacity style={exploreStyles.closeButton} onPress={handleClose}>
        <Text style={{ color: "#fff", fontSize: 18 }}>←</Text>
      </TouchableOpacity>

      {/* HEADING: either the text or the image preview */}
      <View style={{ alignItems: "center", marginBottom: 16 }}>
        {searchText ? (
          <Text style={[exploreStyles.sectionTitle, { marginTop: 12 }]}>
            {searchText}
          </Text>
        ) : imageUri ? (
          <Image
            source={{ uri: imageUri }}
            style={{ width: Dimensions.get("window").width * 0.6, height: 150, resizeMode: "cover", borderRadius: 8 }}
          />
        ) : null}
      </View>

      {loading && page === 1 ? (
        <View style={{ flex: 1, justifyContent: "center", alignItems: "center" }}>
          <ActivityIndicator size="large" color="white" />
        </View>
      ) : (
        <FlatList
          data={displayed}
          keyExtractor={(item) => item._id}
          renderItem={renderItem}
          numColumns={2}
          columnWrapperStyle={profileStyles.row}
          contentContainerStyle={profileStyles.grid}
          showsVerticalScrollIndicator={false}
          onEndReached={loadMore}
          onEndReachedThreshold={0.5}
          ListFooterComponent={() => (
            <>
              {loading && hasMore && (
                <View style={{ alignItems: "center", paddingVertical: 10 }}>
                  <ActivityIndicator size="small" color="white" />
                </View>
              )}
              {!hasMore && (
                <View style={{ alignItems: "center", paddingVertical: 15 }}>
                  <Text style={{ color: "white", fontSize: 14 }}>
                    No more products available.
                  </Text>
                </View>
              )}
            </>
          )}
        />
      )}
    </View>
  );
}
