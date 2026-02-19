// app/screens/HomeScreen.tsx
import axios from "axios";
import { useRouter } from "expo-router";
import { debounce } from "lodash";
import React, { useCallback, useEffect, useState } from "react";
import {
  ActivityIndicator,
  Dimensions,
  FlatList,
  Text,
  View,
} from "react-native";

import { getProducts } from "../../api/feedApi";
import SlideItem, { FeedItem } from "../../components/SlideItem";
import { useAuth } from "../../contexts/AuthContext";
import { styles } from "../../styles/index.styles";

const { height } = Dimensions.get("window");
const LIKE_API = "http://172.16.144.191:8000/api/customers/likes";
const GET_LIKES_API = (uid: string) =>
  `http://172.16.144.191:8000/api/customers/${uid}/likes`;

const HomeScreen: React.FC = () => {
  const { user } = useAuth();
  const router = useRouter();
  const uid = user?._id;

  const [imageFeedData, setImageFeedData] = useState<FeedItem[]>([]);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(false);
  const [hasMore, setHasMore] = useState(true);
  const [likedIds, setLikedIds] = useState<string[]>([]);

  // load likes on mount / when uid changes
  useEffect(() => {
    if (!uid) return;
    axios
      .get(GET_LIKES_API(uid))
      .then((res) =>
        setLikedIds(res.data.products.map((p: FeedItem) => p.id))
      )
      .catch(console.error);
  }, [uid]);

  // paginated fetch
  const fetchData = useCallback(
    debounce(async () => {
      if (loading || !hasMore) return;
      setLoading(true);
      try {
        const products = await getProducts(page);
        if (products.length) {
          setImageFeedData((prev) => [...prev, ...products]);
          setHasMore(products.length >= 10);
          setPage((p) => p + 1);
        } else {
          setHasMore(false);
        }
      } catch (err: any) {
        console.error("[FETCH ERROR]", err.message);
      } finally {
        setLoading(false);
      }
    }, 300),
    [page, loading, hasMore]
  );

  // initial load
  useEffect(() => {
    fetchData();
  }, []);

  const handleLike = async (productId: string) => {
    if (!uid) {
      router.replace("/screens/signInScreen");
      return;
    }

    const already = likedIds.includes(productId);

    if (already) {
      // if already liked, just unlike locally and decrement count
      setLikedIds((prev) => prev.filter((id) => id !== productId));
      setImageFeedData((prev) =>
        prev.map((item) =>
          item.id === productId
            ? {
                ...item,
                likes: (parseInt(item.likes, 10) - 1).toString(),
              }
            : item
        )
      );
      return;
    }

    // attempt to like
    try {
      await axios.post(LIKE_API, { uid, productId });

      // success → toggle locally
      setLikedIds((prev) => [...prev, productId]);
      setImageFeedData((prev) =>
        prev.map((item) =>
          item.id === productId
            ? {
                ...item,
                likes: (parseInt(item.likes, 10) + 1).toString(),
              }
            : item
        )
      );
    } catch (err: any) {
      // if server says "already liked", treat it as success
      if (
        axios.isAxiosError(err) &&
        err.response?.status === 400
      ) {
        setLikedIds((prev) => [...prev, productId]);
        setImageFeedData((prev) =>
          prev.map((item) =>
            item.id === productId
              ? {
                  ...item,
                  likes: (parseInt(item.likes, 10) + 1).toString(),
                }
              : item
          )
        );
      } else {
        // other errors silently logged
        console.error("[LIKE ERROR]", err);
      }
    }
  };

  return (
    <View style={{ flex: 1, backgroundColor: "black" }}>
      <View style={styles.topNav}>
        <View style={styles.navCenter}>
          <Text style={styles.tabActive}>My Feed</Text>
        </View>
      </View>

      <FlatList
        data={imageFeedData}
        renderItem={({ item }) => (
          <SlideItem item={item} likedIds={likedIds} onLike={handleLike} />
        )}
        keyExtractor={(item) => item.id}
        pagingEnabled
        showsVerticalScrollIndicator={false}
        snapToAlignment="start"
        decelerationRate="fast"
        onEndReachedThreshold={0.5}
        onEndReached={fetchData}
        getItemLayout={(_, index) => ({
          length: height,
          offset: height * index,
          index,
        })}
        initialNumToRender={5}
        maxToRenderPerBatch={5}
        windowSize={10}
        removeClippedSubviews={false}
        ListFooterComponent={
          <View style={styles.loaderContainer}>
            {loading && <ActivityIndicator size="large" color="#fff" />}
          </View>
        }
      />
    </View>
  );
};

export default HomeScreen;
