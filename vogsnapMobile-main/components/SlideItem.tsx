import { MaterialIcons } from "@expo/vector-icons";
import { useRouter } from "expo-router";
import React, { memo, useEffect, useState } from "react";
import {
  Alert,
  Dimensions,
  FlatList,
  Image,
  NativeScrollEvent,
  NativeSyntheticEvent,
  Pressable,
  Share,
  Text,
  TouchableOpacity,
  View,
} from "react-native";
import { useAuth } from "../contexts/AuthContext";
import { styles } from "../styles/index.styles";

const { width } = Dimensions.get("window");

export interface FeedItem {
  id: string;
  user: string;
  caption: string;
  music: string;
  likes: string;
  comments: string;
  bookmarks: string;
  shares: string;
  local_images: string[];
  pricing?: {
    regular_price?: number;
    currency?: string;
  };
}

interface SlideItemProps {
  item: FeedItem;
  likedIds: string[];
  onLike: (productId: string) => void;
}

const SlideItem = memo(({ item, likedIds, onLike }: SlideItemProps) => {
  const [imageIndex, setImageIndex] = useState(0);
  const [isFollowed, setIsFollowed] = useState(false);
  const { user, token } = useAuth();
  const isLoggedIn = !!user && !!token;
  const router = useRouter();

  // On mount, check if user follows this brand/user
  useEffect(() => {
    if (!isLoggedIn) {
      setIsFollowed(false);
      return;
    }

    const checkFollowStatus = async () => {
      try {
        const res = await fetch(
          `http://172.16.144.191:8000/api/customers/${user._id}/is-following/${item.user}`
        );
        if (!res.ok) throw new Error("Failed to fetch follow status");
        const data = await res.json();
        setIsFollowed(data.isFollowing);
      } catch (error) {
        console.error("Follow status check error:", error);
        setIsFollowed(false);
      }
    };

    checkFollowStatus();
  }, [user, item.user, isLoggedIn]);

  const handleScroll = (e: NativeSyntheticEvent<NativeScrollEvent>) => {
    const idx = Math.round(e.nativeEvent.contentOffset.x / width);
    setImageIndex(idx);
  };

  const handleLike = () => {
    if (!isLoggedIn) {
      router.push("/screens/signInScreen");
      return;
    }
    onLike(item.id);
  };

  const navigateToDetails = () => {
    if (!isLoggedIn) {
      router.push("/screens/signInScreen");
      return;
    }
    router.push(`/screens/ProductDetailsScreen?id=${item.id}`);
  };

  const handleShare = async () => {
    try {
      await Share.share({
        message: "Check out VogSnap — the fashion discovery app! 🔥 https://vogsnap.app",
      });
    } catch {
      Alert.alert("Error", "Failed to share content");
    }
  };

  // Follow/unfollow toggle handler
  const handleFollowPress = async (e: any) => {
    e.stopPropagation();
    if (!isLoggedIn) {
      router.push("/screens/signInScreen");
      return;
    }

    try {
      if (!isFollowed) {
        // Follow
        const res = await fetch(
          `http://172.16.144.191:8000/api/customers/${user._id}/follow/${item.user}`,
          { method: "POST" }
        );
        if (!res.ok) throw new Error("Failed to follow");
        setIsFollowed(true);
        Alert.alert("Followed", `You followed @${item.user}!`);
      } else {
        // Unfollow
        const res = await fetch(
          `http://172.16.144.191:8000/api/customers/${user._id}/unfollow/${item.user}`,
          { method: "DELETE" }
        );
        if (!res.ok) throw new Error("Failed to unfollow");
        setIsFollowed(false);
        Alert.alert("Unfollowed", `You unfollowed @${item.user}.`);
      }
    } catch (error) {
      console.error("Follow/unfollow error:", error);
      Alert.alert("Error", "Could not update follow status.");
    }
  };

  return (
    <View style={styles.slideContainer}>
      {/* Image Carousel */}
      <FlatList
        horizontal
        pagingEnabled
        data={item.local_images}
        renderItem={({ item: uri }) => (
          <View style={styles.imageContainer}>
            <Image
              source={{ uri }}
              style={styles.image}
              resizeMode="contain"
              // onError={(e) => console.error("[IMAGE ERROR]", uri, e.nativeEvent.error)}
            />
          </View>
        )}
        keyExtractor={(_, idx) => `${item.id}-${idx}`}
        showsHorizontalScrollIndicator={false}
        onScroll={handleScroll}
        scrollEventThrottle={16}
      />

      {/* Dots */}
      <View style={styles.dotsContainer}>
        {item.local_images.map((_, idx) => (
          <View
            key={idx}
            style={[styles.dot, idx === imageIndex ? styles.activeDot : styles.inactiveDot]}
          />
        ))}
      </View>

      {/* Actions */}
      <View style={styles.rightActions}>
        <TouchableOpacity style={styles.iconButton} onPress={handleLike}>
          <MaterialIcons
            name={likedIds.includes(item.id) ? "favorite" : "favorite-border"}
            size={28}
            color={likedIds.includes(item.id) ? "red" : "white"}
          />
        </TouchableOpacity>
        <Text style={styles.iconLabel}>{item.likes}</Text>

        <TouchableOpacity style={styles.iconButton} onPress={navigateToDetails}>
          <MaterialIcons name="shopping-cart" size={28} color="white" />
        </TouchableOpacity>
        <Text style={styles.iconLabel}>{item.bookmarks}</Text>

        <TouchableOpacity style={styles.iconButton} onPress={handleShare}>
          <MaterialIcons name="share" size={28} color="white" />
        </TouchableOpacity>
        <Text style={styles.iconLabel}>{item.shares}</Text>
      </View>

      {/* Bottom Overlay */}
      <Pressable
        onPress={() => router.push(`/screens/ProductDetailsScreen?id=${item.id}`)}
        style={({ pressed }) => [
          styles.bottomOverlay,
          { backgroundColor: pressed ? "rgba(0, 0, 0, 0.4)" : "rgba(0, 0, 0, 0.3)" },
        ]}
      >
        <View style={styles.userRow}>
          <Text style={styles.username}>@{item.user}</Text>

          {/* Follow / Following button */}
          <TouchableOpacity
            style={[
              styles.followButton,
              isFollowed ? { backgroundColor: "#4caf50" } : { backgroundColor: "#2196f3" },
            ]}
            onPress={handleFollowPress}
          >
            <Text style={[styles.followText, { color: "white" }]}>
              {isFollowed ? "Following" : "Follow"}
            </Text>
          </TouchableOpacity>
        </View>

        <Text style={styles.caption}>{item.caption}</Text>

        <Text style={styles.price}>
          {item.pricing?.currency} {item.pricing?.regular_price ?? "N/A"}
        </Text>

        <View style={styles.musicRow}>
          <Text style={styles.music}>{item.music}</Text>
        </View>
      </Pressable>
    </View>
  );
});

export default SlideItem;