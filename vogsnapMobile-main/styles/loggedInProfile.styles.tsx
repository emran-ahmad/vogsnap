import { StyleSheet } from "react-native";

export const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: "#121212",
    paddingTop: '20%',
    paddingHorizontal: 16,
    marginBottom: 70,

  },
  header: {
    flexDirection: "row",
    alignItems: "center",
    marginBottom: 24,
  },
  avatar: {
    width: 100,
    height: 100,
    borderRadius: 50,
  },
  cameraButton: {
    position: "absolute",
    bottom: 0,
    right: 0,
    backgroundColor: "white",
    padding: 6,
    borderRadius: 20,
  },
  nameBlock: {
    marginLeft: 16,
    flex: 1,
  },
  nameRow: {
    flexDirection: "row",
    alignItems: "center",
  },
  username: {
    fontSize: 26,
    fontWeight: "600",
    color: "white",
  },
  editIcon: {
    marginLeft: 8,
  },
  nameInput: {
    fontSize: 26,
    fontWeight: "600",
    color: "white",
    borderBottomWidth: 1,
    borderBottomColor: "white",
    paddingVertical: 2,
  },
  email: {
    color: "#ccc",
    textDecorationLine: "underline",
    marginTop: 4,
  },
  tabs: {
    marginTop: 10,
    flexDirection: "row",
    justifyContent: "space-around",
   
  
  },
  tabItem: {
    alignItems: "center",
    padding: '4%'
  },
  tabUnderline: {
    marginTop: 4,
    width: 24,
    height: 2,
    backgroundColor: "white",
    borderRadius: 1,
  },
  grid: {
    paddingBottom: 16,
  },
  row: {
    justifyContent: "space-between",
    marginBottom: 16,
  },
  card: {
    backgroundColor: "#1e1e1e",
    borderRadius: 12,
    width: "48%",
    padding: 8,
    position: "relative",
 
   
  },
  cardImage: {
    width: "100%",
    height: 200,
    borderRadius: 8,
    marginBottom: 8,
  },
  cardTitle: {
    color: "white",
    fontWeight: "500",
    marginBottom: 4,
  },
  cardPrice: {
    color: "#aaa",
    marginBottom: 8,
  },
  cardHeart: {
    position: "absolute",
    bottom: 12,
    right: 12,
  },

  
  emptyText: { color: "white", fontSize: 16 },
  center: { flex:1, justifyContent:"center", alignItems:"center", marginBottom:'40%' },
});
