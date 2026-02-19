import { Ionicons } from '@expo/vector-icons';
import { useRouter } from 'expo-router';
import React, { useEffect, useRef, useState } from 'react';
import {
    FlatList,
    StyleSheet,
    TextInput,
    TouchableOpacity,
    View,
} from 'react-native';
import { BrandCard } from '../../components/BrandCard';

interface BrandType {
  _id: string;
  name: string;
  url: string;
}

export default function BrandsScreen() {
  const router = useRouter();
  const [brands, setBrands] = useState<BrandType[]>([]);
  const [search, setSearch] = useState('');
  const [animatedSearch, setAnimatedSearch] = useState('');
  const index = useRef(0);

  // Fetch brands from your FastAPI route
  useEffect(() => {
    fetch('http://172.16.144.191:8000/api/brands')
      .then((res) => res.json())
      .then((data: BrandType[]) => setBrands(data))
      .catch((err) => console.error('Error fetching brands:', err));
  }, []);

  // Animated placeholder when search is empty
  useEffect(() => {
    let timer: ReturnType<typeof setInterval>;
    const placeholder = 'Search Brands';
    if (!search) {
      setAnimatedSearch('');
      index.current = 0;
      timer = setInterval(() => {
        setAnimatedSearch(placeholder.slice(0, index.current + 1));
        index.current++;
        if (index.current >= placeholder.length) clearInterval(timer);
      }, 100);
    } else {
      setAnimatedSearch('');
    }
    return () => clearInterval(timer);
  }, [search]);

  // Navigate via expo-router (serializing brand as JSON)
  const handleCardPress = (item: BrandType) => {
    router.push({
      pathname: '/screens/BrandProfile',
      params: { brand: JSON.stringify(item) },
    });
  };

  const filtered = brands.filter((b) =>
    b.name.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <View style={styles.container}>
      <View style={styles.searchContainer}>
        <Ionicons name="search" size={20} color="#ccc" />
        <TextInput
          placeholder={animatedSearch}
          placeholderTextColor="#ccc"
          style={styles.searchInput}
          value={search}
          onChangeText={setSearch}
        />
        {search.length > 0 && (
          <TouchableOpacity onPress={() => setSearch('')}>
            <Ionicons name="close-circle" size={20} color="#ccc" />
          </TouchableOpacity>
        )}
      </View>

      <FlatList
        data={filtered}
        showsVerticalScrollIndicator={false}
        keyExtractor={(item, idx) => `${item._id}_${idx}`}
        renderItem={({ item }) => (
          <BrandCard item={item} onPress={handleCardPress} />
        )}
        numColumns={2}
        columnWrapperStyle={{ justifyContent: 'space-between' }}
        contentContainerStyle={{ paddingBottom: 100 }}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#121212',
    paddingTop: 60,
    paddingHorizontal: 12,
  },
  searchContainer: {
    flexDirection: 'row',
    backgroundColor: '#2a2a2a',
    alignItems: 'center',
    paddingHorizontal: 10,
    borderRadius: 10,
    marginBottom: 20,
    height: 40,
  },
  searchInput: {
    flex: 1,
    color: '#fff',
    marginLeft: 10,
  },
});
