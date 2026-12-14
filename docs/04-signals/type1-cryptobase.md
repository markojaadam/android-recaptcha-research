# Type-1 / signal 33: CryptoBase boundary

## Corrected model

A clean first-flow MRR contains a populated Type-1 container. This rules out the early explanation that Type-1 is only a continuation token copied from a prior MRR. The current flow constructs an `ExecuteRequest` with a nonce and execute ID, gets a `CryptoBaseClient`, calls `execute()`, reads `ExecuteResult.getPayload()`, Base64-decodes that payload, parses an intermediate message, normalizes wrapper fields, and embeds the result in MRR.

```text
ExecuteRequest(nonce, execute ID)
  → CryptoBaseClient.execute()
  → ExecuteResult payload
  → Base64-decoded intermediate protobuf
  → wrapper string-to-bytes conversion
  → MRR Type-1 / signal 33
```

This call path identifies the application-side adapter. It does not reveal the opaque token algorithm behind CryptoBase. The implementation could span DEX, native, or service code; the observed boundary alone cannot choose among those possibilities.

## Message shape

The populated branch contains repeated wrappers and an installation/execute identifier. A wrapper carries type 1 in field 4 and its signal bytes in field 6. The nested signal has ID 33 in field 2; its typed value uses a large Base64URL string in field 11. In one clean run that string was 6,860 bytes and decoded to 5,145 bytes. The envelope had byte fields 1, 2, 3, and 5, with a large high-entropy field 2 of 5,090 bytes. A second sample changed both a short field and the large field length, which argues against a static package constant.

The visible normalization maps intermediate wrapper string field 5 to bytes field 6 and string field 7 to bytes field 8 after Base64 decoding. Other fields and the container identifier are retained. The decompiler showed an apparently inverted null check around the payload; successful non-null execution requires the opposite branch condition. That is a decompilation correction, not a claim about a new cryptographic property.

## Boundary of the result

The presence, placement, and adapter transformation of Type-1 are established. The token's internal construction and any server evaluation are not. An empty Type-1 wrapper can preserve structural protobuf shape, but it does not reproduce the populated clean flow.
