# Fixed-build opcode catalog

The studied VM image maps 89 signed selector bytes to 66 semantic variants. Aliases share a variant. This table is tied to the captured build; it does not assert that another image uses the same selector positions. The operation summaries describe the studied implementation and should be read with the runtime model and validation limits.

Catalog SHA-256: `34d8cd0fad974175a8a4f15fe980ee96e8a3246fd631624c61e7ecb27eaea2a6`. Semantics SHA-256: `5650d5e40681dcf99645e03dfeac3c263ed3baab01c8405b50d427ee668c7518`.

| Family | Variant | Selectors | Mnemonic | Inline operands | Semantics |
| --- | ---: | --- | --- | --- | --- |
| zzo | 0 | -7, -84 | `add_long` | — | pop a, pop b; push Java-long a + b |
| zzo | 1 | -54 | `add_double` | — | pop a, pop b; push double a + b |
| zzo | 2 | -34, -70 | `concat_typed` | — | pop two zzv values and concatenate them |
| zzo | 3 | -56 | `push_nulls` | svarint | read count; push count null wrappers |
| zzo | 4 | -48, -89 | `and_long` | — | pop a, pop b; push Java-long a & b |
| zzo | 5 | -14, -30 | `bitwise_not_long` | — | pop value; push Java-long value XOR -1 |
| zzo | 6 | -60, -75 | `or_long` | — | pop a, pop b; push Java-long a \| b |
| zzo | 7 | -45, -79 | `xor_long` | — | pop a, pop b; push Java-long a ^ b |
| zzo | 8 | -18, -83 | `call_indirect` | — | pop target PC; push return frame (return PC, stack base 0, parent base); jump |
| zzo | 9 | -13, -32 | `invoke_reflect` | — | pop result-mode, argument list, receiver/constructor descriptor, and Method; invoke reflectively |
| zzo | 10 | -63 | `xor_zzn` | — | pop seed, 16-byte key, payload; XOR payload with a new zzn stream |
| zzo | 11 | -88 | `divide_double` | — | pop divisor, dividend; push dividend / divisor |
| zzo | 12 | -47, -85 | `divide_long` | — | pop divisor, dividend; push Java-long dividend / divisor |
| zzo | 13 | -39, -62 | `drop` | — | discard the top stack value |
| zzo | 14 | -23, -42 | `load_relative` | — | pop relative offset; duplicate that stack entry |
| zzo | 15 | -61 | `load_frame_relative_dynamic` | — | pop displacement; duplicate stack entry addressed from the current call-frame base |
| zzo | 16 | -21 | `load_frame_relative` | svarint | read displacement; duplicate stack entry addressed from current call-frame base |
| zzo | 17 | -25 | `equals_typed` | — | compare two typed values for equality; push 1 or 0 |
| zzo | 18 | -3 | `resolve_class` | — | pop class-name string; resolve primitive or Class.forName |
| zzo | 19 | -10 | `resolve_method` | — | pop parameter-type list, method name, Class; push reflected Method |
| zzo | 20 | -67 | `index_typed` | — | pop index, fallback, collection/string value; push indexed element with negative-index support |
| zzp | 0 | -28 | `jump_if_true` | — | pop target PC then condition; jump when condition != 0 |
| zzp | 1 | -29 | `list_insert` | — | pop index, value, list; insert value and push mutated list |
| zzp | 2 | -24 | `jump_if_false` | — | pop target PC then condition; jump when condition == 0 |
| zzp | 3 | -12 | `list_size` | — | pop list; push its size |
| zzp | 4 | -76 | `blob_length` | — | pop zzv/blob value; push underlying byte length |
| zzp | 5 | -43 | `log_double` | — | pop double; push Math.log(value) |
| zzp | 6 | -65, -66 | `logical_and` | — | pop two integer truth values; push 1 iff both are nonzero |
| zzp | 7 | -11 | `logical_not` | — | pop integer truth value; push 1 iff it is zero |
| zzp | 8 | -19, -72 | `logical_or` | — | pop two integer truth values; push 1 unless both are zero |
| zzp | 9 | -27 | `less_than_typed` | — | compare two typed values with zzan(false); push compare < 0 |
| zzp | 10 | -71 | `clone_vm_context` | — | pop target PC; clone the current stack into a new VM context and push a zzr handle |
| zzp | 11 | -53 | `cast_value` | — | pop target Class and value; convert value to that class |
| zzp | 12 | -16, -86 | `modulo_long` | — | pop divisor, dividend; push Java-long dividend % divisor |
| zzp | 13 | -33 | `multiply_double` | — | pop a, pop b; push double a * b |
| zzp | 14 | -37 | `multiply_long` | — | pop a, pop b; push Java-long a * b |
| zzp | 15 | -8 | `make_list` | — | pop count; pop that many wrappers, reverse, and push list |
| zzp | 16 | -9 | `pow_double` | — | pop exponent then base; push Math.pow(exponent, base) in decompiled pop order |
| zzp | 17 | -74, -80 | `push_null` | — | push null |
| zzp | 18 | -40 | `push_double_le` | blob_64 | read fixed 64-bit blob, little-endian; push Double.longBitsToDouble |
| zzp | 19 | -1 | `push_sint` | svarint | read ZigZag varint and push signed long |
| zzp | 20 | -38 | `push_bytes` | svarint, blob_bits | read bit length, require nonnegative byte alignment, then read bytes |
| zzq | -1 | -46, -49 | `push_const_minus_1` | — | push signed long constant -1 |
| zzq | -2 | -5, -55 | `push_const_minus_2` | — | push signed long constant -2 |
| zzq | 0 | -58, -73 | `push_const_0` | — | push signed long constant 0 |
| zzq | 1 | -41, -44 | `push_const_1` | — | push signed long constant 1 |
| zzq | 2 | -20, -51 | `push_const_2` | — | push signed long constant 2 |
| zzq | 3 | -15, -82 | `push_const_3` | — | push signed long constant 3 |
| zzq | 4 | -17, -69 | `push_const_4` | — | push signed long constant 4 |
| zzq | 7 | -59, -64 | `push_const_7` | — | push signed long constant 7 |
| zzs | 0 | -52 | `return_frame` | — | unwind the top call frame and restore its return PC/base |
| zzs | 1 | -36 | `list_remove` | — | pop index and list; remove indexed element; push mutated list |
| zzs | 2 | -35 | `append_serialized` | — | pop typed value and byte buffer; append value serialization |
| zzs | 3 | -2 | `append_varint` | — | pop integer and byte buffer; append protobuf varint |
| zzs | 4 | -57 | `store_frame_relative` | svarint | read displacement; pop value and store into call-frame-relative slot |
| zzs | 5 | -68 | `shift_left_long` | — | pop value, distance; push Java-long value << distance |
| zzs | 6 | -81 | `unsigned_shift_right_long` | — | pop value, distance; push Java-long value >>> distance |
| zzs | 7 | -6 | `subtract_double` | — | pop a, pop b; push double a - b |
| zzs | 8 | -78 | `subtract_long` | — | pop a, pop b; push Java-long a - b |
| zzs | 9 | -77 | `swap_relative` | — | pop offset and value; exchange value with stack-relative slot |
| zzs | 10 | -50 | `swap_frame_relative_dynamic` | — | pop displacement and value; exchange with current-frame-relative slot |
| zzs | 11 | -22 | `swap_frame_relative` | svarint | read displacement; pop value; exchange with current-frame-relative slot and push prior value |
| zzs | 12 | -87 | `move_relative_to_top` | — | pop offset; remove the addressed stack value and push it on top |
| zzs | 13 | -31 | `call_direct` | — | pop target PC and new stack base; push return frame; jump |
| zzs | 14 | -26 | `rewrap_object` | — | pop raw object wrapper and push alternate object wrapper |
| zzs | 15 | -4 | `unpack_list` | — | pop list wrapper and push each element in iteration order |

Selector identities and run-specific object IDs are deliberately omitted. The table documents operations, not a live execution or a server decision.
