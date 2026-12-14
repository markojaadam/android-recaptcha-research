# Tagged values, sparse stack, and frames

## Value model

| Tag | Value kind | Relevant behavior |
| ---: | --- | --- |
| 1 | EMPTY | Sentinel / absent value |
| 2 | OBJECT | Java or Android object, identity-sensitive |
| 3 | LONG | Java signed 64-bit arithmetic and narrowing |
| 4 | BLOB | Immutable byte array, UTF-8 conversion when requested |
| 5 | LIST | Ordered tagged children; recursive copying/serialization |
| 6 | CALLABLE | VM operation reference, identity-sensitive |
| 7 | DOUBLE | IEEE-754 value |

Typed comparison requires compatible tags. LONG, BLOB, LIST, and DOUBLE can compare by value. OBJECT and CALLABLE depend on identity in the relevant comparison mode. Treating every wrapper as a Python primitive loses class, null, and identity distinctions at the host boundary. Blob concatenation preserves receiver-before-argument order; reversing it can produce a plausible length and an incorrect cryptographic input.

Serialization is tag-specific: LONG uses ZigZag varint, BLOB uses an unsigned length varint followed by bytes, LIST uses an element-count varint followed by serialized children, and DOUBLE uses eight little-endian IEEE-754 bytes. Integer arithmetic and conversion must follow Java signed-width semantics, not Python's unbounded integer behavior.

## Sparse stack addressing

The stack stores wrappers in a backing list and maintains a separate logical depth. Pop clears the vacated slot and decrements depth; it does not shrink the list. The studied limits are 3,518 logical stack entries and 1,152 frames.

```text
resolve(offset >= 0) = depth - 1 - offset
resolve(offset < 0)  = -offset - 1
```

Thus `0` is the current top, `1` the next value down, `-1` the bottom slot, and `-2` the second slot from the bottom. Frame-relative handlers use the current frame base in addition to the signed displacement. This mattered in the shared signal helper: interpreting a displacement as an absolute slot yielded incorrect key construction while leaving many simple arithmetic traces apparently valid.

## Calls and returns

A frame carries a return PC, a stack base, and a third field controlling parent-base cleanup. On return, execution seeks to the saved PC; when the cleanup discriminator is zero, values above the saved base are popped. The root invocation pushes an argument and a return slot before its frame. Functions write results into that slot. A model that simply pops a return value from the top will get nested calls and stack cleanup wrong.

The VM also retains global slots between exported calls. Bootstrap initialization is one-time, setup writes context, and Type-3 reads it. Persistent state is a semantic property of the interpreter, not merely a replay convenience.
