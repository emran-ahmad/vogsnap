import { Dimensions, Platform, StyleSheet } from "react-native";
const { width } = Dimensions.get("window");

export const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: "#000",
    paddingTop: Platform.OS === "ios" ? 50 : 20,
  },
  headerTitle: {
    marginTop: "20%",
    fontSize: 32,
    fontWeight: "bold",
    color: "#fff",
    textAlign: "center",
    marginBottom: 20,
  },
  searchContainer: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: "#333",
    borderRadius: 28,
    paddingHorizontal: 20,
    height: 52,
    marginHorizontal: 20,
    marginBottom: 15,
  },
  searchInput: {
    flex: 1,
    fontSize: 16,
    color: "#fff",
    marginLeft: 10,
  },
  cameraWrapper: {
    marginLeft: 12,
    padding: 6,
    backgroundColor: "#444",
    borderRadius: 20,
  },
  clearButton: {
  
  },
  backButton: {
    position: "absolute",
    top: Platform.OS === "ios" ? 50 : 20,
    left: 20,
    zIndex: 10,
  },
  loaderOverlay: {
    position: "absolute",
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    backgroundColor: "rgba(0,0,0,0.5)",
    justifyContent: "center",
    alignItems: "center",
    zIndex: 1000,
    elevation: 1000,
  },
  errorText: {
    color: "red",
    textAlign: "center",
    marginVertical: 10,
    zIndex: 20,
  },
  section: {
    marginTop: 16,
    marginBottom: 24,
  },
 
  productRow: {
    paddingLeft: 16,
    paddingRight: 8,
  },
  card: {
    width: 160,
    justifyContent: "space-around",
    alignItems: "flex-start",
    backgroundColor: "#1a1a1a",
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
    color: "white",
    fontSize: 14,
    maxWidth: "80%",
    marginBottom: 10,
    marginLeft: 10,
  },
  moreCard: {
    width: 160,
    justifyContent: "center",
    alignItems: "center",
    backgroundColor: "#2a2a2a",
    borderRadius: 16,
    marginLeft: 12,
  },
  moreText: {
    color: "#fff",
    fontWeight: "600",
    fontSize: 16,
  },
  noResultsText: {
    textAlign: "center",
    marginTop: 40,
    fontSize: 16,
    color: "#888",
  },
  imagePreviewContainer: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent:"flex-start",
    left:30
  },
  imagePreview: {
    width: 80,
    height: 80,
    borderRadius: 8,
    marginRight: 12,

  },

  textPreviewContainer: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent:"flex-start",
    left:30
  },
  searchPreviewText: {
    color: "#fff",
    fontSize: 24,
    fontWeight: "600",
    marginRight: 12,
  },

  sectionTitle: {
    fontSize: 24,
    fontWeight: "700",
    color: "#fff",
    marginLeft: 16,
    marginBottom: 12,
  },
  
});
