import { Dimensions, StyleSheet } from "react-native";
const { height, width } = Dimensions.get("window");

export const styles = StyleSheet.create({
  topNav: {
    position: "absolute",
    top: 50,
    zIndex: 10,
    width: "100%",
    paddingHorizontal: 16,
    flexDirection: "row",
    justifyContent: "center",
    alignItems: "center",
  },
  navCenter: {
    flexDirection: "row",
    columnGap: 10,
    alignItems: "center",
  },
  tabInactive: {
    color: "#ccc",
    fontSize: 16,
  },
  tabActive: {
    color: "white",
    fontSize: 17,
    fontWeight: "700",
    borderBottomWidth: 2,
    borderBottomColor: "white",
  },
  slideContainer: {
    width,
    height,
    backgroundColor: "black",
  },
  imageContainer: {
    width,
    height,
  },
  image: {
    width: "100%",
    height: "100%",
  },
  dotsContainer: {
    position: "absolute",
    bottom: "12%",
    alignSelf: "center",
    flexDirection: "row",
    gap: 6,
  },
  dot: {
    width: 6,
    height: 6,
    borderRadius: 3,
  },
  activeDot: {
    backgroundColor: "white",
    width: 10,
    height: 10,
    borderRadius: 5,
  },
  inactiveDot: {
    backgroundColor: "#888",
  },
  rightActions: {
    position: "absolute",
    top: "67%",
    right: 5,
    transform: [{ translateY: -150 }],
    alignItems: "center",
  },
  avatar: {
    height: 50,
    width: 50,
    borderRadius: 25,
    borderWidth: 2,
    borderColor: "white",
    backgroundColor: "#ccc",
    marginBottom: 16,
  },
  iconButton: {
    alignItems: "center",
    marginBottom: 16,
    backgroundColor: "rgba(0,0,0,0.4)",
    borderRadius: 30,
    padding: 8,
    zIndex: 10,
    marginTop: 10

  },
  iconLabel: {
    color: 'rgba(0,0,0,0.4)',
    fontSize: 12,
    marginTop: -10,
    textAlign: 'center',
  },
  
  bottomOverlay: {
    position: "absolute",
    width: "100%",
    bottom: 82,
    left: 0,
    right: 100,
    padding: 10,
    backgroundColor: "rgba(0,0,0,0.4)",
  },
  username: {
    color: "white",
    fontWeight: "bold",
    fontSize: 15,
    marginBottom: 4,
  },
  caption: {
    color: "white",
    fontSize: 14,
    marginBottom: 4,
  },
  musicRow: {
    flexDirection: "row",
    alignItems: "center",
    columnGap: 6,
  },
  music: {
    color: "white",
    fontSize: 13,
  },
  loaderContainer: {
    flex: 1,
    justifyContent: "center",
    alignItems: "center",
  },
  price: {
    color: "white",
    fontSize: 14,
    fontWeight: "600",
  },

  userRow: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 4,
  },

  
  followButton: {
    backgroundColor: '#fff',
    paddingHorizontal: 12,
    paddingVertical: 4,
    borderRadius: 20,
    left: 10,
    bottom: 2,
  },
  
  followText: {
    color: '#000',
    fontWeight: '600',
    fontSize: 14,
  },
  
});
