# Gate record schema

`artifacts/eval/fgate.json` and the `gates` block of every run-card share one schema, keyed by falsifier id. The object binds both the signed threshold registry and a signed export profile. A record whose key is absent from §5, whose threshold or arm roster disagrees with the registry, or whose disposition disagrees with the selected profile is rejected before the acceptance rule is evaluated.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "omniverso/gate-record",
  "type": "object",
  "required": ["registry_digest", "export_profile_id", "export_profile_digest", "gates"],
  "additionalProperties": false,
  "properties": {
    "registry_digest": { "type": "string", "pattern": "^sha256:[0-9a-f]{64}$" },
    "export_profile_id": { "type": "string", "minLength": 1 },
    "export_profile_digest": { "type": "string", "pattern": "^sha256:[0-9a-f]{64}$" },
    "gates": {
      "type": "object",
      "minProperties": 53,
      "maxProperties": 53,
      "propertyNames": {
        "enum": [                 "F-Gphi", "F-AV", "F-CHI", "F-KEY", "F-DIV",
                 "F-CB", "F-MI", "F-EPI", "F-CYC",
                 "F-J1a", "F-J1b", "F-J1c", "F-J2", "F-J3", "F-J4", "F-J5",
                 "F-J6", "F-J7", "F-J8",
                 "F-SPEC", "F-UGAP", "F-TTS", "F-ENT", "F-MN", "F-Dev",
                 "F-MAT", "F-M4", "F-M5", "F-M6", "F-M7", "F-M8",
                 "F-JUDGE", "F-BAI", "F-IND", "F-C1", "F-C2", "F-C3", "F-C4",
                 "F-COV", "F-DIL", "F-ORAC", "F-BIN", "F-SET",
                 "F-SIGN", "F-DEP",
                 "F-IMGT", "F-VHH", "F-LIAB", "F-CAN", "F-PAIR",
                 "F-IMM", "F-GLY", "F-GLY-REF"]
      },
      "additionalProperties": {
        "type": "object",
        "required": ["release_disposition", "scientific_scope", "status", "arms",
                     "pass", "evidence_path", "underpowered", "evaluated_utc"],
        "additionalProperties": false,
        "properties": {
          "release_disposition": {
            "enum": ["required", "feature_conditional", "diagnostic", "not_applicable"]
          },
          "scientific_scope": {
            "enum": ["registered_endpoint_only", "implementation_only", "diagnostic_only",
                     "source_blocked", "feature_unavailable"]
          },
          "status": {
            "enum": ["evaluated", "partial", "blocked_mixed", "blocked_source_incomplete",
                     "blocked_missing_assets", "blocked_no_implementation",
                     "source_unavailable", "not_evaluated"]
          },
          "arms": {
            "type": "object",
            "minProperties": 1,
            "additionalProperties": {
              "oneOf": [
                {
                  "type": "object",
                  "required": ["status", "value", "threshold", "comparison", "bound", "sample",
                               "method", "evaluation_set_digest"],
                  "additionalProperties": false,
                  "properties": {
                    "status": { "const": "evaluated" },
                    "value": { "type": "number" },
                    "threshold": { "type": "number" },
                    "comparison": { "enum": ["ge", "le", "gt", "lt"] },
                    "sample": {
                      "type": "object",
                      "minProperties": 1,
                      "additionalProperties": { "type": "integer", "minimum": 1 }
                    },
                    "method": { "type": "string", "minLength": 1 },
                    "evaluation_set_digest": {
                      "type": "string", "pattern": "^sha256:[0-9a-f]{64}$"
                    },
                    "bound": {
                      "oneOf": [
                        { "type": "null" },
                        {
                          "type": "object",
                          "required": ["value", "direction", "confidence_level"],
                          "additionalProperties": false,
                          "properties": {
                            "value": { "type": "number" },
                            "direction": { "enum": ["lower", "upper"] },
                            "confidence_level": {
                              "type": "number", "exclusiveMinimum": 0, "exclusiveMaximum": 1
                            }
                          }
                        }
                      ]
                    }
                  }
                },
                {
                  "type": "object",
                  "required": ["status", "reason", "evidence_path"],
                  "additionalProperties": false,
                  "properties": {
                    "status": {
                      "enum": ["blocked_source_incomplete", "blocked_missing_assets",
                               "blocked_no_implementation", "source_unavailable", "not_evaluated"]
                    },
                    "reason": { "type": "string", "minLength": 1 },
                    "evidence_path": { "type": "string", "minLength": 1 }
                  }
                }
              ]
            }
          },
          "pass":                     { "type": ["boolean", "null"] },
          "evidence_path":            { "type": "string", "minLength": 1 },
          "underpowered":             { "type": ["boolean", "null"] },
          "evaluated_utc": {
            "oneOf": [
              { "type": "null" },
              { "type": "string", "format": "date-time" }
            ]
          }
        },
        "allOf": [
          {
            "if": { "properties": { "status": { "const": "evaluated" } }, "required": ["status"] },
            "then": {
              "properties": {
                "pass": { "type": "boolean" },
                "evaluated_utc": { "type": "string", "format": "date-time" }
              }
            },
            "else": {
              "properties": {
                "pass": { "type": "null" }
              }
            }
          },
          {
            "if": {
              "properties": { "status": { "const": "partial" } },
              "required": ["status"]
            },
            "then": {
              "properties": {
                "evaluated_utc": { "type": "string", "format": "date-time" }
              }
            },
            "else": {
              "if": {
                "properties": { "status": { "const": "evaluated" } },
                "required": ["status"]
              },
              "else": {
                "properties": { "evaluated_utc": { "type": "null" } }
              }
            }
          },
          {
            "if": {
              "properties": {
                "status": { "enum": ["evaluated", "partial"] }
              },
              "required": ["status"]
            },
            "then": {
              "properties": { "underpowered": { "type": "boolean" } }
            },
            "else": {
              "properties": { "underpowered": { "type": "null" } }
            }
          }
        ]
      }
    }
  }
}
```

`additionalProperties: false` makes unknown ids and fields errors. The 53-key minimum and maximum, combined with the 53-member name enum, require exactly one record for every registered id. Each row carries the export-profile disposition and scientific scope declared by the signed registry. F-DIV may use `status="evaluated"`, `release_disposition="diagnostic"`, and `scientific_scope="implementation_only"`; its consumer is intrinsic continuous-flow numerical qualification.

Every registered arm is represented separately. An evaluated arm carries its statistic, threshold, direction, method, evaluation-set digest, named sample-unit counts, and failure-side bound. A non-evaluated arm carries a typed blocker, reason, and evidence path. F-MAT may be `partial` when one arm is evaluated and another lacks an asset; the row then has `pass=null`. A non-strict floor (`comparison="ge"`) reads a lower bound and a non-strict ceiling (`comparison="le"`) reads an upper bound. `gt` and `lt` are reserved for explicitly strict registry criteria. `bound:null` is permitted for F-J1c's registered $p$-value and exact finite-enumeration arms named by the registry. F-IMGT's whole-domain agreement arm requires its exact-binomial lower bound; its deterministic count arms use null bounds.

**The JSON Schema checks shape; the semantic validator decides the gate.** The validator loads the immutable registry named by `registry_digest` and the immutable profile named by `export_profile_id`/`export_profile_digest`. It verifies the exact row and arm roster, disposition, scientific scope, statistic identity, method, evaluation-set digest, thresholds, comparisons, confidence levels, and required sample-unit names and minima.

It then derives the row `status` from the arms. All arms evaluated gives `evaluated`; a mixture of evaluated and non-evaluated arms gives `partial`; no evaluated arms and every arm sharing one blocker kind gives that blocker status; every arm blocked with the arms disagreeing on blocker kind gives `blocked_mixed`. A caller-supplied status that disagrees with the derived value is rejected.

For `evaluated` or `partial` rows, `underpowered` is the disjunction of sample-minimum failures among evaluated arms; for a wholly blocked row it is `null`, meaning “no sample was evaluated,” not “adequately powered.” A disagreeing value is rejected, and an evaluated row below a required minimum derives `pass=false`.

For each evaluated arm the validator compares the registered failure-side bound with the threshold, or the raw value only for an allowed null-bound arm. It derives the row conjunction and rejects a caller-supplied `pass` that disagrees. `partial` and blocked rows carry `pass=null`.

Required rows must pass; a failing feature-conditional row must be absent from the emitted capability manifest; diagnostic and not-applicable rows never affect export. This recomputation prevents a schema-valid `pass:true` from clearing a failed bound, an undersized sample, an impossible arm/status combination, or an incomplete conjunction.

Two pairs of keys in the enum are adjacent in name and must not be collapsed by a reader or a writer. **F-GLY and F-GLY-REF are distinct keys with distinct consumers**: F-GLY certifies the shielding scalar for the conditioning feature and the epitope-admission gate, F-GLY-REF certifies its entry into the reference measure $\nu$, and a gate record citing F-GLY for the reference-measure use is invalid rather than merely imprecise. **F-J1a/F-J1b/F-J1c** are three keys over one head: every complete record carries all three, each either evaluated or explicitly non-evaluated, and the admission decision reads their conjunction.
