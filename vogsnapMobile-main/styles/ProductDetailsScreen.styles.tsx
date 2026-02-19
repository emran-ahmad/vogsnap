import { StyleSheet } from "react-native";

export const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: "#121212",
  },
  imageContainer: {
    position: "relative",
    height: 250,
    backgroundColor: "#1E1E1E",
    justifyContent: "center",
    alignItems: "center",
    marginTop: "10%",
  },
  shoeImage: {
    marginTop: "15%",
    width: "90%",
    height: "80%",
  },
  backButton: {
    position: "absolute",
    top: 50,
    left: 10,
    zIndex: 10,
    backgroundColor: "#333",
    borderRadius: 16,
    height: 32,
    width: 32,
    alignItems: "center",
    justifyContent: "center",
  },
  hearButton: {
    position: "absolute",
    top: 50,
    right: 10,
    zIndex: 10,
    backgroundColor: "#333",
    borderRadius: 16,
    height: 32,
    width: 32,
    alignItems: "center",
    justifyContent: "center",
  },
  favoriteButton: {
    position: "absolute",
    top: 40,
    right: 20,
    backgroundColor: "#333",
    borderRadius: 30,
    padding: 8,
    zIndex: 10,
  },
  detailsContainer: {
    padding: 20,
  },
  titleRow: {
    flexDirection: "row",
    justifyContent: "space-between",
  },
  productTitle: {
    fontSize: 18,
    color: "white",
    fontWeight: "medium",
    maxWidth: "75%",
  },
  category: {
    fontSize: 16,
    color: "#8899aa",
    marginTop: 4,
  },
  price: {
    fontSize: 24,
    color: "white",
    fontWeight: "medium",
    position: "absolute",
    right: 0,
  },
  ratingRow: {
    flexDirection: "row",
    alignItems: "center",
    marginVertical: 12,
  },
  reviewText: {
    color: "#bbb",
    marginLeft: 8,
  },
  description: {
    marginTop: 20,
    fontSize: 14,
    color: "#bbb",
  },
  section: {
    marginBottom: 40,
    marginTop: 20,
  },
  sectionTitle: {
    fontSize: 18,
    color: "white",
    fontWeight: "600",
    marginBottom: 10,
  },
  sizeRow: {
    flexDirection: "row",
    justifyContent: "flex-start",
    width: "80%",
    flexWrap: "wrap",
    marginBottom: '10%',

    
   
  },
  sizeButton: {
    padding: 10,
    margin: 5,
    borderWidth: 1,
    borderRadius: 5,
    justifyContent: "center",
    alignItems: "center",
    width: "auto", 
    maxWidth: 80, 
     backgroundColor:'white'
  },
  selectedSizeButton: {
    borderColor: "red",
  },
  sizeText: {
    fontSize: 14,
    textAlign: "center",
    maxWidth: "100%", // Ensure text stays within the button's width
    overflow: "hidden",
    textOverflow: "ellipsis", // Add ellipsis when text overflows
  },
  selectedSizeText: {
    color: "red",
    fontWeight: "bold",
  },
  colorRow: {
    flexDirection: "row",
    alignItems: "center",
  },
  colorCircle: {
    width: 30,
    height: 30,
    borderRadius: 15,
    marginRight: 20,
    borderWidth: 2,
    borderColor: "transparent",
  },
  selectedColorCircle: {
    borderColor: "white",
  },
  cartButton: {
    position: "absolute",
    bottom: 20,
    left: 20,
    right: 20,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    borderColor: "#fff",
    borderWidth: 1,
    paddingVertical: 12,
    borderRadius: 12,
    backgroundColor: "#1E1E1E",
    marginBottom: '2%'


  },
  cartButtonText: {
    color: "white",
    fontWeight: "bold",
    fontSize: 16,
  },
  loadingContainer: {
    flex: 1,
    justifyContent: "center",
    alignItems: "center",
    backgroundColor: "black",
  },
  errorContainer: {
    flex: 1,
    justifyContent: "center",
    alignItems: "center",
    backgroundColor: "#fff",
    padding: 20,
  },
  errorText: {
    fontSize: 18,
    color: "red",
    textAlign: "center",
  },
  cartButtonDisabled: {
    position: "absolute",
    bottom: 20,
    left: 20,
    right: 20,
    backgroundColor: "#555",
    paddingVertical: 16,
    borderRadius: 30,
    alignItems: "center",
    zIndex: 10,
  },
  
});
