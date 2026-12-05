/** Architecture rules (fitness functions) checked by dependency-cruiser 18.9.0.
 *  Every rule's `comment` is printed on failure: it says what is wrong and how to fix it. */
module.exports = {
  forbidden: [
    {
      name: "domain-is-independent",
      severity: "error",
      comment:
        "The domain must not import infrastructure or api code (architecture ADR). " +
        "Fix: define an interface in src/domain and implement it in src/infrastructure.",
      from: { path: "^src/domain/" },
      to: { path: "^src/(infrastructure|api)/" },
    },
    {
      name: "infrastructure-not-from-api-only",
      severity: "error",
      comment:
        "Only src/api may wire up infrastructure. Fix: inject the implementation from src/api " +
        "instead of importing it in another layer.",
      from: { path: "^src/", pathNot: "^src/(api|infrastructure)/" },
      to: { path: "^src/infrastructure/" },
    },
    {
      name: "no-circular",
      severity: "error",
      comment: "Circular dependency. Fix: extract the shared part into a module both can import.",
      from: {},
      to: { circular: true },
    },
  ],
  options: {
    doNotFollow: { path: "node_modules" },
    tsPreCompilationDeps: true,
  },
};
