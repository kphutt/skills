The plan required a pull to be a split of the type's JSON export, and at the same time required the written files to stay byte for byte the same. The library's export put ${KEY} placeholders back in place of values held in its state, so it was not the plain read the command line's files came from. The plan did not check the export it built on.

The project's own words later: https://github.com/rockcarver/frodo-lib/blob/3dd680318dec86f2cb60d3e15ce0879b0c8a5528/decisions/core/0028-the-library-turns-configuration-into-file-sets-through-the-types-own-read-and-write.md

> the code did none of them: a pull reads the entity with the read of its owner, because an export puts a placeholder back for a value that the state holds

Where it could be seen that day: src/ops/IdmConfigOps.ts at aed6517bd1bee058b111a605956d1edb09f27548, the comment on substituteEntityWithEnv, which exportConfigEntities applies: 'On export, replace the values that the state holds (`setEnv`, `setEnvs`) in a configuration object with their'
