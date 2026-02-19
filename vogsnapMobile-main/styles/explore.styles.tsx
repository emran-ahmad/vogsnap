import { Platform, StyleSheet } from 'react-native';
export const TAB_BAR_HEIGHT = Platform.OS === 'ios' ? 80 : 60;

export const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#000',
    paddingTop: 50,
  },
  categoryWrapper: {
    backgroundColor: '#000',
    paddingBottom: 10,
    borderBottomWidth: 1,
    borderBottomColor: '#222',
  },
  categoryScroll: {
    paddingHorizontal: 12,
  },
  categoryItem: {
    alignItems: 'center',
    marginRight: 16,
  },
  categoryCircle: {
    width: 64,
    height: 64,
    borderRadius: 32,
    backgroundColor: '#1a1a1a',
    justifyContent: 'center',
    alignItems: 'center',
    borderWidth: 1,
    borderColor: '#fff',
    marginBottom: 4,
  },
  categoryInitial: {
    color: '#fff',
    fontSize: 16,
  },
  categoryText: {
    color: '#fff',
    fontSize: 12,
  },
  contentContainer: {
    paddingBottom: TAB_BAR_HEIGHT + 16, // enough space so last row scrolls above tab bar
  },
  section: {
    marginTop: 16,
    marginBottom: 24,
  },
  sectionTitle: {
    color: '#fff',
    fontSize: 18,
    fontWeight: '600',
    marginLeft: 16,
    marginBottom: 8,
  },
  productRow: {
    paddingLeft: 16,
    paddingRight: 8,
  },
  card: {
    width: 160,
    justifyContent: 'space-around',
    alignItems: 'flex-start',
    backgroundColor: '#1a1a1a',
    borderRadius: 16,
    marginLeft: 12,
  },
  cardImage: {
    width: "100%",
    height: 200,
    borderRadius: 8,
    marginBottom: 8,
  },
  cardTitle: {
    color: 'white',
    fontSize: 14,
    maxWidth:'80%',
    justifyContent:'space-between',
    marginBottom: 10,
    left: 10
  },
  moreCard: {
    width: 160,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#1a1a1a',
    borderRadius: 16,
    marginLeft: 12,
  },
  moreText: {
    color: '#fff',
    fontSize: 16,
  },
  columnWrapper: {
    justifyContent: 'space-between',
    paddingHorizontal: 16,
    marginBottom: 16,
  },
  closeButton: {
    position: "absolute",
    marginLeft: 10,
    top: '7%',
    zIndex: 10,
    backgroundColor: "#333",
    borderRadius: 16,
    height: 32,
    width: 32,
    alignItems: "center",
    justifyContent: "center",
  },

  row: {
    justifyContent: 'space-between',
    paddingHorizontal: 16,
    marginBottom: 16,
  },
  // add padding around the grid
  grid: {
    paddingHorizontal: 16,
    paddingBottom: 32,
  },
});
