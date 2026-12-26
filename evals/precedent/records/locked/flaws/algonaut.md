The plan replaced each generated response type with one written by hand. Those types contain other generated types, which all need wrapping as well. About 142 would have to be copied and kept in step each time the code is generated again.

The project's own words later: https://github.com/manuelmauro/algonaut/blob/65c365bfc61c2c732baadc815f4578893c932833/docs/adr/relocate-generated-models.md

> Carrying that strategy to completion does not scale.

Where it could be seen that day: The plan says "Each is one struct + one conversion + one method return-type swap", but it also says wrapping all of them is a multi-PR effort. The folder `algonaut_algod/src/models` held 71 generated files that day, many of them using one another.
