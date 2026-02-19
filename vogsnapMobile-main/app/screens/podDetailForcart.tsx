// screens/ProductDetailsScreen.tsx
import { Ionicons } from "@expo/vector-icons";
import { router, useLocalSearchParams } from "expo-router";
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
import { styles } from "../../styles/ProductDetailsScreen.styles";

interface Product {
  _id: string;
  user: string;
  brand_name: string;
  title: string;
  caption: string;
  description: string;

  music: string;
  likes: string;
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

const ProductDetailsScreen: React.FC = () => {
  const { id } = useLocalSearchParams<{ id: string }>();
  const [product, setProduct] = useState<Product | null>(null);
  const [loading, setLoading] = useState(true);
  const [selectedSize, setSelectedSize] = useState<string | null>(null);
  // const [selectedColor, setSelectedColor] = useState<string>("red");
  const [isAddedToCart, setIsAddedToCart] = useState(false);

  useEffect(() => {
    const fetchProduct = async () => {
      try {
        const response = await fetch(`http://172.16.144.191:8000/api/product/${id}`);
        if (!response.ok) throw new Error("Failed to fetch product");
        const data = await response.json();
        setProduct(data);
      } catch (error) {
        console.error("Failed to fetch product:", error);
      } finally {
        setLoading(false);
      }
    };
    fetchProduct();
  }, [id]);

  const getImageUrl = (localPath: string) => {
    const parts = localPath.split("/images_storage/");
    if (parts.length === 2) {
      return `${BASE_IMAGE_URL}/${parts[1]}`;
    }
    return "https://via.placeholder.com/300";
  };

  const handleSizePress = (size: string) => setSelectedSize(size);
  // const handleColorPress = (color: string) => setSelectedColor(color);

const handleAddToCart = async () => {
  if (!selectedSize) {
    Alert.alert(
      'Select Size',
      'Please select a size before confirming.',
      [
        { text: 'OK', onPress: () => console.log('No size selected') }
      ],
      { cancelable: true }
    );
    return; // important: stop here if size not selected
  }

  Alert.alert(
    'Product Selected',
    `${product?.title ?? "Unknown Title"}\nBrand: ${product?.brand_name ?? "Unknown Brand"}\nPrice: PKR ${product?.pricing?.sale_price ?? "N/A"}\nSelected Size: ${selectedSize}`,
    [
      { text: 'OK', onPress: () => router.back()}
    ],
    { cancelable: true }
  );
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
      {/* fixed Back & Favorite */}
      <TouchableOpacity
        style={styles.backButton}
        onPress={() => router.back()}
      >
        <Ionicons name="arrow-back" size={24} color="white" />
      </TouchableOpacity>
      {/* <TouchableOpacity style={styles.favoriteButton}>
        <AntDesign name="hearto" size={24} color="white" />
      </TouchableOpacity> */}

      <ScrollView showsVerticalScrollIndicator={false} bounces={true}>
        {/* --- Image Carousel --- */}
        <View style={[styles.imageContainer, { height: IMAGE_HEIGHT }]}>
          <ScrollView
            horizontal
            pagingEnabled
            showsHorizontalScrollIndicator={true}
            showsVerticalScrollIndicator={false}
          >
            {(product.local_images.length > 0
              ? product.local_images
              : [""]
            ).map((imgPath, idx) => (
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
                  source={{
                    uri: imgPath
                      ? getImageUrl(imgPath)
                      : "https://via.placeholder.com/300",
                  }}
                  style={{ width: "100%", height: "100%" }}
                  resizeMode="cover"
                />
              </View>
            ))}
          </ScrollView>
        </View>

        {/* --- Details --- */}
        <View style={styles.detailsContainer}>
          <View style={styles.titleRow}>
            <View>
              <Text style={styles.productTitle}>{product.title}</Text>
              <Text style={styles.category}>{product.brand_name}</Text>
            </View>
            <Text style={styles.price}>
              {product.pricing?.currency}{" "}
              {product.pricing?.sale_price ?? "N/A"}
            </Text>
          </View>

          <Text style={styles.description}>
            {product.description || "No description available."}
          </Text>

          {/* --- Size Selection --- */}
          {product.availability?.sizes?.length ? (
            <View style={styles.section}>
              <Text style={styles.sectionTitle}>Size</Text>
              <View style={styles.sizeRow}>
                {product.availability.sizes.map((sizeObj, index) => (
                  <TouchableOpacity
                    key={sizeObj.size || index}
                    style={[
                      styles.sizeButton,
                      selectedSize === sizeObj.size &&
                        styles.selectedSizeButton,
                    ]}
                    onPress={() => handleSizePress(sizeObj.size)}
                  >
                    <Text
                      style={[
                        styles.sizeText,
                        selectedSize === sizeObj.size &&
                          styles.selectedSizeText,
                      ]}
                    >
                      {sizeObj.size}
                    </Text>
                  </TouchableOpacity>
                ))}
              </View>
            </View>
          ) : null}
        </View>
      </ScrollView>

      {/* fixed Add to Cart */}
      <TouchableOpacity
        style={[
          styles.cartButton,
          isAddedToCart && styles.cartButtonDisabled,
        ]}
        onPress={handleAddToCart}
        disabled={isAddedToCart}
      >
        <Text style={styles.cartButtonText}>
          {isAddedToCart ? "cart Updated" : "Confirm Product Details"}
        </Text>
      </TouchableOpacity>
    </View>
  );
};

export default ProductDetailsScreen;
