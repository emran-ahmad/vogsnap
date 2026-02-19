import { Ionicons } from "@expo/vector-icons";
import axios from "axios";
import { router } from "expo-router";
import React, { useEffect, useState } from "react";
import {
  ActivityIndicator,
  Alert,
  FlatList,
  Image,
  Text,
  TouchableOpacity,
  View,
} from "react-native";
import { useAuth } from "../contexts/AuthContext";
import { styles as loggedInProfileStyles } from "../styles/loggedInProfile.styles";


interface FeedItem {
  _id: string;
  id: string;
  user: string;
  caption: string;
  music: string;
  brand_name: string;
  likes: string;
  bookmarks: string;
  shares: string;
  availability?: {
    status: string;
    sizes: [];
  };
  local_images?: string[];
  pricing?: {
    regular_price?: number;
    currency?: string;
  };
}

const navigateToDetails = (p: FeedItem) => {
    router.push(`/screens/ProductDetailsScreen?id=${p._id}`);
  };

export default function ProfileLikeTab() {
  const { user, token } = useAuth();
  const [likedItems, setLikedItems] = useState<FeedItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!user || !token) {
      setLoading(false);
      return;
    }

    axios
      .get(`http://172.16.144.191:8000/api/customers/${user._id}/likes`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      })
      .then((res) => {
        const products: FeedItem[] = res.data.products || [];
        setLikedItems(
          products.filter((p) => p.local_images && p.local_images.length > 0)
        );
      })
      .catch((err) => {
        console.error("[FETCH LIKES ERROR]", err);
        Alert.alert("Error", "Could not load your liked products");
      })
      .finally(() => setLoading(false));
  }, [user, token]);

  const handleUnlike = (productId: string) => {
    if (!user || !token) return;

    Alert.alert(
      "Confirm",
      "Are you sure you want to unlike this product?",
      [
        { text: "Cancel" },
        {
          text: "Unlike",
          style: "destructive",
          onPress: () => {
            axios
              .delete(
                `http://172.16.144.191:8000/api/customers/${user._id}/likes/${productId}`,
                {
                  headers: {
                    Authorization: `Bearer ${token}`,
                  },
                }
              )
              .then(() => {
                setLikedItems((prev) =>
                  prev.filter((item) => item._id !== productId)
                );
              })
              .catch((err) => {
                console.error("[UNLIKE ERROR]", err);
                Alert.alert("Error", "Could not unlike the product");
              });
          },
        },
      ],
      { cancelable: true }
    );
  };

  if (loading) {
    return (
      <View style={loggedInProfileStyles.center}>
        <ActivityIndicator size="large" color="white" />
      </View>
    );
  }

  if (!likedItems.length) {
    return (
      <View style={loggedInProfileStyles.center}>
        <Text style={loggedInProfileStyles.emptyText}>No Liked Products</Text>
      </View>
    );
  }

  return (
    <FlatList
      data={likedItems}
      keyExtractor={(item) => item._id}
      numColumns={2}
      columnWrapperStyle={loggedInProfileStyles.row}
      contentContainerStyle={loggedInProfileStyles.grid}
      showsVerticalScrollIndicator={false}
      renderItem={({ item }) => {
        const rawPath = item.local_images?.[0];
        if (!rawPath) return null;

        const cleaned = rawPath.replace(/^.*images_storage\//, "");
        const encoded = encodeURI(cleaned);
        const fullUrl = `http://172.16.144.191:8001/${encoded}`;

        return (
          <TouchableOpacity
            style={loggedInProfileStyles.card}
            onPress={() => navigateToDetails(item)}
          >
            <Image
              source={{ uri: fullUrl }}
              style={loggedInProfileStyles.cardImage}
            />
            <Text style={loggedInProfileStyles.cardTitle}>
              {item.brand_name}
            </Text>
            <Text style={loggedInProfileStyles.cardTitle}>
              {item.availability?.status}
            </Text>
            <TouchableOpacity
              style={loggedInProfileStyles.cardHeart}
              onPress={(e) => {
                e.stopPropagation(); // prevent parent click
                handleUnlike(item._id);
              }}
            >
              <Ionicons name="heart" size={20} color="red" />
            </TouchableOpacity>
          </TouchableOpacity>
        );
      }}
    />
  );
}
