// app/screens/ShoppingCart.tsx
import { AntDesign, Entypo } from "@expo/vector-icons";
import axios from "axios";
import { useRouter } from "expo-router";
import React, { FC, useEffect, useState } from "react";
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

import { useAuth } from "../contexts/AuthContext";
import { styles } from "../styles/ShoppingCart.styles";

const { height } = Dimensions.get("window");
const BASE_URL = "http://172.16.144.191:8000";
const BASE_IMAGE_URL = "http://172.16.144.191:8001";

type Product = {
  _id: string;
  title: string;
  brand_name: string;
  local_images: string[];
  pricing: {
    regular_price: number;
    sale_price: number;
    discount_percentage: number;
    currency: string;
  };
};

type GroupedCartItem = {
  product: Product;
  quantity: number;
};

const ShoppingCart: FC = () => {
  const { user, token } = useAuth();
  const router = useRouter();

  const [cartItems, setCartItems] = useState<Product[]>([]);
  const [groupedCart, setGroupedCart] = useState<GroupedCartItem[]>([]);
  const [loading, setLoading] = useState(true);

  // Redirect to sign in if not logged in
  useEffect(() => {
    if (!user) {
      router.replace("/screens/signInScreen");
    }
  }, [user]);

  // Fetch cart for current user
  const fetchCartProducts = async () => {
    if (!user || !token) return;

    try {
      const res = await axios.get<{ products: Product[] }>(
        `${BASE_URL}/api/customers/${user._id}/cart`,
        { headers: { Authorization: `Bearer ${token}` } }
      );
      setCartItems(res.data.products);
    } catch (e) {
      console.error("[CART FETCH ERROR]", e);
      Alert.alert("Error", "Failed to load cart products.");
    } finally {
      setLoading(false);
    }
  };

  // Group duplicates into quantity counts
  const groupProducts = (products: Product[]) => {
    const map: Record<string, GroupedCartItem> = {};
    products.forEach((p) => {
      if (map[p._id]) map[p._id].quantity++;
      else map[p._id] = { product: p, quantity: 1 };
    });
    setGroupedCart(Object.values(map));
  };

  useEffect(() => {
    fetchCartProducts();
  }, [user]);

  useEffect(() => {
    groupProducts(cartItems);
  }, [cartItems]);

  // Local add/remove
  const addProductLocally = (p: Product) =>
    setCartItems((prev) => [...prev, p]);

  const removeOneLocally = (id: string) => {
    setCartItems((prev) => {
      const idx = prev.findIndex((c) => c._id === id);
      if (idx === -1) return prev;
      const next = [...prev];
      next.splice(idx, 1);
      return next;
    });
  };

  const removeAllLocally = (id: string) =>
    setCartItems((prev) => prev.filter((c) => c._id !== id));

  // Totals
  const subtotal = cartItems.reduce(
    (sum, it) => sum + (it.pricing.sale_price ?? it.pricing.regular_price),
    0
  );
  const deliveryFee = 0;
  const total = subtotal + deliveryFee;

  // Navigate to product detail
  const navigateToDetails = (p: Product) => {
    router.push(`/screens/ProductDetailsScreen?id=${p._id}`);
  };

  // Decrease quantity or remove
  const handleDecrease = (item: GroupedCartItem) => {
    if (item.quantity > 1) {
      removeOneLocally(item.product._id);
    } else {
      Alert.alert(
        "Remove Item",
        "Are you sure you want to remove this product from your cart?",
        [
          { text: "Cancel", style: "cancel" },
          {
            text: "Remove",
            style: "destructive",
            onPress: async () => {
              if (!user || !token) return;
              try {
                await axios.delete(`${BASE_URL}/api/customers/cart`, {
                  headers: { Authorization: `Bearer ${token}` },
                  data: { uid: user._id, productId: item.product._id },
                });
                removeAllLocally(item.product._id);
              } catch (e) {
                console.error("[REMOVE ERROR]", e);
                Alert.alert("Error", "Failed to remove item from server.");
              }
            },
          },
        ]
      );
    }
  };

  // Increase quantity locally
  const handleIncrease = (item: GroupedCartItem) => {
    addProductLocally(item.product);
  };

  if (loading) {
    return (
      <View style={[styles.container, { justifyContent: "center", alignItems: "center" }]}>
        <ActivityIndicator size="large" color="white" />
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <ScrollView
        showsVerticalScrollIndicator={false}
        contentContainerStyle={{ paddingBottom: height * 0.03 }}
      >
        <Text style={styles.subheading}>Total Items: {cartItems.length}</Text>

        {groupedCart.map((item) => {
          const rel = item.product.local_images[0].split("images_storage/")[1];
          const uri = `${BASE_IMAGE_URL}/${rel}`;

          return (
            <View key={item.product._id} style={styles.itemContainer}>
              <TouchableOpacity
                onPress={() => navigateToDetails(item.product)}
                style={{ flexDirection: "row", flex: 1, alignItems: "center" }}
                activeOpacity={0.8}
              >
                <Image source={{ uri }} style={styles.image} />
                <View style={styles.details}>
                  <Text style={styles.title}>{item.product.title}</Text>
                  <Text style={styles.text}>Brand: {item.product.brand_name}</Text>
                  <Text style={styles.price}>
                    {item.product.pricing.currency}{" "}
                    {item.product.pricing.sale_price ??
                      item.product.pricing.regular_price}
                  </Text>
                </View>
              </TouchableOpacity>

              <View style={styles.quantityControls}>
                <TouchableOpacity
                  onPress={() => handleDecrease(item)}
                  style={styles.iconBtn}
                >
                  <AntDesign name="minus" size={16} color="red" />
                </TouchableOpacity>
                <Text style={styles.quantity}>{item.quantity}</Text>
                <TouchableOpacity
                  onPress={() => handleIncrease(item)}
                  style={styles.iconBtn}
                >
                  <AntDesign name="plus" size={16} color="white" />
                </TouchableOpacity>
              </View>
            </View>
          );
        })}

        <View style={styles.summary}>
          <View style={styles.row}>
            <Text style={styles.text}>SubTotal</Text>
            <Text style={styles.text}>{groupedCart[0]?.product.pricing.currency} {subtotal}</Text>
          </View>
          <View style={styles.row}>
            <Text style={styles.text}>Delivery</Text>
            <Text style={styles.text}>{groupedCart[0]?.product.pricing.currency} {deliveryFee}</Text>
          </View>
          <View style={[styles.row, { marginTop: 15 }]}>
            <Text style={styles.total}>Total</Text>
            <Text style={styles.total}>{groupedCart[0]?.product.pricing.currency} {total}</Text>
          </View>
        </View>
      </ScrollView>

      <TouchableOpacity
        style={[styles.button, { bottom: height * 0.03 }]}
        onPress={() => router.push("/screens/ShippingAddressScreen01")}
      >
        <Text style={styles.buttonText}>Proceed to Check Out</Text>
        <Entypo name="chevron-right" size={20} color="white" style={styles.arrow} />
      </TouchableOpacity>
    </View>
  );
};

export default ShoppingCart;
