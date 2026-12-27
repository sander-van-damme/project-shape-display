export default {
  base: "./",
  build: {
    rollupOptions: { output: { manualChunks: { geometry: ["three"] } } },
  },
};
