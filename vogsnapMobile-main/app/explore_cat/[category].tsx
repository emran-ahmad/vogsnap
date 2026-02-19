import { Ionicons } from "@expo/vector-icons";
import { router, useLocalSearchParams } from "expo-router";
import React, { useEffect, useState } from "react";
import {
    ActivityIndicator,
    FlatList,
    Image,
    StatusBar,
    Text,
    TouchableOpacity,
    View,
} from "react-native";

// Import styles
import { styles as exploreStyles } from "../../styles/explore.styles";
import { styles as profileStyles } from "../../styles/loggedInProfile.styles";

const PRODUCTS_API = "http://172.16.144.191:8000/api/products";
const BASE_IMAGE_URL = "http://172.16.144.191:8001";

export default function ExploreCategoryScreen() {
  const { category } = useLocalSearchParams<{ category: string }>();
  const [products, setProducts] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(1);
  const [hasMore, setHasMore] = useState(true);

  useEffect(() => {
    if (!category) return;

    const fetchProducts = async () => {
      setLoading(true);
      try {
        let apiUrl = "";
        if (category === "Men" || category === "Women" || category === "Kids") {
          apiUrl = `${PRODUCTS_API}/gender/${category}?page=${page}&limit=5`;
        } else {
          apiUrl = `${PRODUCTS_API}/filter/${encodeURIComponent(category)}?page=${page}&limit=5`;
        }

        const res = await fetch(apiUrl);

        if (res.status === 404) {
          setHasMore(false);
          return;
        }

        if (!res.ok) throw new Error(`HTTP ${res.status}`);

        const data = await res.json();

        if (data.length < 5) {
          setHasMore(false);
        }

        setProducts((prev) => [...prev, ...data]);
      } catch (err) {
        console.error("Fetch products failed:", err);
      } finally {
        setLoading(false);
      }
    };

    fetchProducts();
  }, [category, page]);

  const handleClose = () => router.back();

  const renderItem = ({ item }: { item: any }) => {
    let imageUrl = item.image;
    if (item.local_images?.length) {
      const parts = item.local_images[0].split("/images_storage");
      if (parts.length === 2) {
        imageUrl = `${BASE_IMAGE_URL}${parts[1]}`;
      }
    }
  
    return (
      <TouchableOpacity
        style={profileStyles.card}
        onPress={() => router.push(`/screens/ProductDetailsScreen?id=${item.id}`)}
      >
        <Image source={{ uri: imageUrl }} style={profileStyles.cardImage} />
        <Text style={profileStyles.cardTitle}>{item.title}</Text>
      </TouchableOpacity>
    );
  };
  

  const loadMore = () => {
    if (!loading && hasMore) {
      setPage((prevPage) => prevPage + 1);
    }
  };

  return (
    <View style={exploreStyles.container}>
      <StatusBar barStyle="light-content" />

      {loading && page === 1 ? (
        <View style={profileStyles.center}>
          <ActivityIndicator size="large" color="white" />
        </View>
      ) : (
        <>
          <TouchableOpacity
            style={exploreStyles.closeButton}
            onPress={handleClose}
          >
            <Ionicons name="arrow-back" size={24} color="#fff" />
          </TouchableOpacity>

          <Text
            style={[
              exploreStyles.sectionTitle,
              { marginLeft: 60, marginTop: 9, marginBottom: 30 },
            ]}
          >
            {category}
          </Text>

          <FlatList
            data={products}
            keyExtractor={(item) => item.id.toString()}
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
        </>
      )}
    </View>
  );
}
