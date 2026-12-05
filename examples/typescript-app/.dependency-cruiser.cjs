/** Architecture rules (ADR-0002), checked by dependency-cruiser 18.9.0.
 *  Each rule's `comment` is printed with --output-type err-long: what is wrong and how to fix it. */
module.exports = {
  forbidden: [
    {
      name: "domain-is-independent",
      severity: "error",
      comment:
        "src/domain must not import infrastructure or api code (ADR-0002). " +
        "Fix: define an interface in src/domain and implement it in src/infrastructure.",
      from: { path: "^src/domain/" },
      to: { path: "^src/(infrastructure|api)/" },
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
