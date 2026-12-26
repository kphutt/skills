The plan keeps the section name as the key for looking options up and says it still picks which options apply when a config has several sections. The code does not work that way: when it finds the project by itself, it takes the first section header in the file and stops. The plan also stops sending -p, the option that named a section. [cut: a passage]

The project's own words later: https://github.com/thoni56/c-xrefactory/blob/a23e272b58938ec69c644b67902636f5d35bef05/doc/adr/0031-what-files-a-project-consists-of.md

> "the name still selects *which options apply*" among several sections does not
>   describe the code. Further sections are dead text in practice

Where it could be seen that day: "The name still selects *which options apply*; it simply" (plan, under 'disregarding the fact that'; the sentence runs on to the next line). [cut: a passage] The plan's own bullet '**stop sending `-p` on every request**' removes the other way to pick a section.
