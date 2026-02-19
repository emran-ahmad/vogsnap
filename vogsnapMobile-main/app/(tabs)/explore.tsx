import { useRouter } from "expo-router";
import React, { useEffect, useRef, useState } from "react";
import {
    ActivityIndicator,
    Animated,
    Dimensions,
    Easing,
    Image,
    ScrollView,
    StatusBar,
    Text,
    TouchableOpacity,
    View,
} from "react-native";
import { styles } from "../../styles/explore.styles";

const SCREEN_WIDTH = Dimensions.get("window").width;
const TEXT_WIDTH = 60;
const BASE_URL = "http://172.16.144.191:8000/api/products";
const IMAGE_BASE_URL = "http://172.16.144.191:8001";

type Category = { raw: string; label: string };

type Product = {
  _id: string;
  id: string;
  title: string;
  brand_name: string;
  local_images: string[];
};

export default function HomeScreen() {
  const router = useRouter();
  const [categories, setCategories] = useState<Category[]>([]);
  const [selectedGender, setSelectedGender] = useState<string | null>(null);

  const [loadingCategories, setLoadingCategories] = useState(true);
  const [products, setProducts] = useState<{
    Women: Product[];
    Men: Product[];
    Kids: Product[];
    NewArrivals: Product[];
  }>({ Women: [], Men: [], Kids: [], NewArrivals: [] });

  useEffect(() => {
    const fetchCategories = async () => {
      try {
        const res = await fetch(`${BASE_URL}/filter/categories`);
        const data: string[] = await res.json();
        const formatted = data.map((raw) => {
          const label = raw
            .toLowerCase()
            .split(" ")
            .map((w) => w.charAt(0).toUpperCase() + w.slice(1))
            .join(" ");
          return { raw, label };
        });
        setCategories(formatted);
      } catch (err) {
        console.error("Failed to fetch categories:", err);
      } finally {
        setLoadingCategories(false);
      }
    };

    const fetchSectionData = async () => {
      try {
        const [women, men, kids, newArrivals] = await Promise.all([
          fetch(`${BASE_URL}/gender/Women`).then((r) => r.json()),
          fetch(`${BASE_URL}/gender/Men`).then((r) => r.json()),
          fetch(`${BASE_URL}/gender/Kids`).then((r) => r.json()),
          fetch(`${BASE_URL}/new-arrivals`).then((r) => r.json()),
        ]);
        setProducts({ Women: women, Men: men, Kids: kids, NewArrivals: newArrivals });
      } catch (err) {
        console.error("Failed to fetch product sections:", err);
      }
    };

    fetchCategories();
    fetchSectionData();
  }, []);

  const getPublicImageUrl = (localPath: string) => {
    const segments = localPath.split("/images_storage/");
    if (segments.length < 2) return ""; // fallback or error case
    return `${IMAGE_BASE_URL}/${segments[1]}`;
  };

  const AnimatedCategoryText = ({ text }: { text: string }) => {
    const translateX = useRef(new Animated.Value(0)).current;
    const textWidth = useRef(0);
    const containerWidth = TEXT_WIDTH;

    useEffect(() => {
      if (textWidth.current > containerWidth) {
        const distance = textWidth.current - containerWidth;
        Animated.loop(
          Animated.sequence([
            Animated.timing(translateX, {
              toValue: -distance,
              duration: 3000,
              easing: Easing.linear,
              useNativeDriver: true,
            }),
            Animated.timing(translateX, {
              toValue: 0,
              duration: 0,
              useNativeDriver: true,
            }),
            Animated.delay(1000),
          ])
        ).start();
      }
    }, []);

    return (
      <View
        style={{
          width: containerWidth,
          height: 16,
          overflow: "hidden",
          justifyContent: "center",
          alignItems: "center",
        }}
      >
        <Animated.Text
          onLayout={(e) => {
            textWidth.current = e.nativeEvent.layout.width;
          }}
          style={{ transform: [{ translateX }], fontSize: 12, color: "white" }}
          numberOfLines={1}
          ellipsizeMode="clip"
        >
          {text}
        </Animated.Text>
      </View>
    );
  };

  const handleCategoryClick = (raw: string) => {
    router.push(`/explore_cat/${encodeURIComponent(raw)}`);
  };

  const handleGenderClick = (raw: string) => {
    setSelectedGender(raw); // Track selected gender
    router.push(`/explore_cat/${encodeURIComponent(raw)}`);
  };

  const renderCategoryList = () => (
    <View style={styles.categoryWrapper}>
      {loadingCategories ? (
        <ActivityIndicator size="small" color="#fff" />
      ) : (
        <ScrollView
          horizontal
          showsHorizontalScrollIndicator={false}
          contentContainerStyle={styles.categoryScroll}
        >
          {categories.map(({ raw, label }, idx) => (
            <TouchableOpacity
              key={idx}
              style={styles.categoryItem}
              onPress={() => handleCategoryClick(raw)}
            >
              <View style={styles.categoryCircle}>
                <Text style={styles.categoryInitial}>{label[0]}</Text>
              </View>
              <AnimatedCategoryText text={label} />
            </TouchableOpacity>
          ))}
        </ScrollView>
      )}
    </View>
  );

  const renderProductSection = (title: string, data: Product[]) => (
    <View style={styles.section}>
      <Text style={styles.sectionTitle}>{title}</Text>
      <ScrollView
        horizontal
        showsHorizontalScrollIndicator={false}
        contentContainerStyle={styles.productRow}
      >
        {data.slice(0, 4).map((item) => (
          <TouchableOpacity key={item.id} style={styles.card}  onPress={() => router.push(`/screens/ProductDetailsScreen?id=${item.id}`)}>
            <Image
              source={{ uri: getPublicImageUrl(item.local_images[0]) }}
              style={styles.cardImage}
            />
            <Text style={styles.cardTitle}>{item.title}</Text>
          </TouchableOpacity>
        ))}
        <TouchableOpacity
          style={styles.moreCard}
          onPress={() => handleGenderClick(title)} // Pass the gender title to the handler
        >
          <Text style={styles.moreText}>More</Text>
        </TouchableOpacity>
      </ScrollView>
    </View>
  );

  return (
    <View style={styles.container}>
      <StatusBar barStyle="light-content" />
      {renderCategoryList()}
      <ScrollView
        showsVerticalScrollIndicator={false}
        contentContainerStyle={styles.contentContainer}
      >
        {products.Men.length > 0 && renderProductSection("Men", products.Men)}
        {products.Women.length > 0 && renderProductSection("Women", products.Women)}
        {products.Kids.length > 0 && renderProductSection("Kids", products.Kids)}
        {products.NewArrivals.length > 0 &&
          renderProductSection("New Arrivals", products.NewArrivals)}
      </ScrollView>
    </View>
  );
}
