import { Ionicons } from '@expo/vector-icons';
import React from 'react';
import {
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from 'react-native';

interface Brand {
  _id: string;
  name: string;
  url: string;   // made mandatory
}

interface Props {
  item: Brand;
  onPress: (item: Brand) => void;
}

export const BrandCard: React.FC<Props> = ({ item, onPress }) => {
  const fontSize =
    item.name.length > 20 ? 14 : item.name.length > 10 ? 16 : 18;

  return (
    <TouchableOpacity 
      style={styles.card} 
      activeOpacity={0.8} 
      onPress={() => onPress(item)}
    >
      <View style={styles.cardBackground}>
        <Text
          style={[styles.brandNamePlaceholder, { fontSize }]}
          numberOfLines={2}
          adjustsFontSizeToFit
        >
          {item.name}
        </Text>
      </View>

      <View style={styles.overlay}>
        <View style={styles.footer}>
          <Text style={styles.brandName}>
            {item.name}{' '}
            <Ionicons name="checkmark-circle" size={16} color="white" />
          </Text>
        </View>
      </View>
    </TouchableOpacity>
  );
};

const styles = StyleSheet.create({
  card: {
    borderRadius: 12,
    width: '48%',
    marginBottom: 20,
    height: 150,
    overflow: 'hidden',
    backgroundColor: '#1e1e1e',
    position: 'relative',
  },
  cardBackground: {
    flex: 1,
    backgroundColor: '#fff',
    justifyContent: 'center',
    alignItems: 'center',
    borderRadius: 12,
    padding: 10,
  },
  brandNamePlaceholder: {
    color: '#000',
    textAlign: 'center',
    fontWeight: 'bold',
  },
  overlay: {
    ...StyleSheet.absoluteFillObject,
    justifyContent: 'flex-end',
    backgroundColor: 'rgba(0,0,0,0.2)',
    paddingTop: 10,
  },
  footer: {
    flexDirection: 'row',
    justifyContent: 'flex-start',
    backgroundColor: 'rgba(0,0,0,0.4)',
    padding: 10,
    alignItems: 'center',
  },
  brandName: {
    color: 'white',
    fontWeight: 'bold',
    fontSize: 14,
    flex: 1,
  },
});
