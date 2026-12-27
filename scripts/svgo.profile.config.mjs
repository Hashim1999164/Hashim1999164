export default {
  multipass: true,
  js2svg: { pretty: false },
  plugins: [
    {
      name: "preset-default",
      params: {
        overrides: {
          cleanupIds: false,
          removeHiddenElems: false,
          removeUnknownsAndDefaults: false,
          removeUselessDefs: false,
          collapseGroups: false,
          convertShapeToPath: false,
          mergePaths: false,
          removeMetadata: false,
          removeDesc: false,
        },
      },
    },
  ],
};
