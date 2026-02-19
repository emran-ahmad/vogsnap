import { Ionicons } from "@expo/vector-icons";
import axios from "axios";
import { Stack, useLocalSearchParams, useRouter } from "expo-router";
import React, { useEffect, useState } from "react";
import {
    ActivityIndicator,
    Alert,
    FlatList,
    StyleSheet,
    Text,
    TouchableOpacity,
    View,
} from "react-native";

type Props = {
  customerId: string;
};

export default function FollowingBrandsScreen() {
  const { customerId } = useLocalSearchParams<Props>();
  const [loading, setLoading] = useState(true);
  const [brands, setBrands] = useState<string[]>([]);
  const router = useRouter();

  useEffect(() => {
    if (!customerId) {
      Alert.alert("Error", "No customer ID provided.");
      router.back();
      return;
    }
    (async () => {
      try {
        const { data } = await axios.get<{ followingBrands: string[] }>(
          `http://172.16.144.191:8000/api/customers/${customerId}/following`
        );
        setBrands(data.followingBrands);
      } catch (err) {
        console.error(err);
        Alert.alert("Error", "Could not fetch followed brands.");
      } finally {
        setLoading(false);
      }
    })();
  }, [customerId]);

  const handleCardPress = (brandId: string) => {
    const brand = {
      _id: brandId,
      name: formatBrandName(brandId),
      url: "",
    };
    router.push({
      pathname: "/screens/BrandProfile",
      params: { brand: JSON.stringify(brand) },
    });
  };

  if (loading) {
    return (
      <View style={styles.loaderContainer}>
        <ActivityIndicator size="large" color="#fff" />
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <Stack.Screen options={{ title: "Following Brands" }} />
      <Text style={styles.heading}>Following</Text>

      {brands.length === 0 ? (
        <Text style={styles.empty}>You’re not following any brands yet.</Text>
      ) : (
        <FlatList
          data={brands}
          keyExtractor={(id) => id}
          renderItem={({ item }) => (
            <TouchableOpacity
              style={styles.card}
              onPress={() => handleCardPress(item)}
            >
              <View style={styles.cardBackground}>
                <Text style={styles.brandNamePlaceholder}>
                  {formatBrandName(item)}
                </Text>
              </View>
              <View style={styles.overlay}>
                <View style={styles.footer}>
                  <Ionicons
                    name="checkmark-circle"
                    size={16}
                    color="white"
                    style={styles.icon}
                  />
                  <Text numberOfLines={1} style={styles.brandName}>
                    {formatBrandName(item)}
                  </Text>
                </View>
              </View>
            </TouchableOpacity>
          )}
          numColumns={2}
          columnWrapperStyle={styles.row}
          showsVerticalScrollIndicator={false}
          contentContainerStyle={styles.listContent}
        />
      )}
    </View>
  );
}

function formatBrandName(id: string) {
  return id.replace(/[_-]/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: "#121212",
    paddingTop: 60,
    paddingHorizontal: 12,
  },
  loaderContainer: {
    flex: 1,
    backgroundColor: "#121212",
    justifyContent: "center",
    alignItems: "center",
  },
  heading: {
    fontSize: 22,
    fontWeight: "700",
    color: "#fff",
    marginBottom: 12,
  },
  empty: {
    color: "#888",
    fontStyle: "italic",
    marginTop: 24,
    textAlign: "center",
  },
  listContent: {
    paddingBottom: 100,
  },
  row: {
    justifyContent: "space-between",
    marginBottom: 12,
  },
  card: {
    borderRadius: 12,
    width: "48%",
    marginBottom: 20,
    height: 150,
    overflow: "hidden",
    backgroundColor: "#1e1e1e",
    position: "relative",
  },
  cardBackground: {
    flex: 1,
    backgroundColor: "#fff",
    justifyContent: "center",
    alignItems: "center",
    borderRadius: 12,
    padding: 10,
  },
  brandNamePlaceholder: {
    color: "#000",
    textAlign: "center",
    fontWeight: "bold",
  },
  overlay: {
    ...StyleSheet.absoluteFillObject,
    justifyContent: "flex-end",
    backgroundColor: "rgba(0,0,0,0.2)",
    paddingTop: 10,
  },
  footer: {
    flexDirection: "row",
    justifyContent: "flex-start",
    backgroundColor: "rgba(0,0,0,0.4)",
    padding: 10,
    alignItems: "center",
  },
  brandName: {
    color: "white",
    fontWeight: "bold",
    fontSize: 14,
    flex: 1,
  },
  icon: {
    marginRight: 6,
  },
});
