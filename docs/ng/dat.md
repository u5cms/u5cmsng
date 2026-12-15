# DAT additions in NG

[u5CMS NG](../ng.md) · [DAT tutorial](../dat.md) · [Parameters a–n](../dat/parameters.md)

## Summary

The NG renderer keeps the fourteen positions of `:dat` and adds two things: sorting and filtering by **submitted form fields**, and a contained failure when one command is wrong. Mark a field with `~`. Existing commands are unaffected, because `~` could not appear in a working command before.

**For** form authors. **Version** NG 20.0.0-alpha.1. **You need** saved records; the examples use a form object `members` with the fields `name` and `age`.

## Sort by a submitted field

Position **i** accepts one or more `~field` terms, each with `ASC` or `DESC`, and an optional `LIMIT`.

```text
[h:]
<ul>
[name,age|members|ALL||1|<li>|</li>| – |~name ASC:dat]
</ul>
[:h]
```

| Position i | Result |
| --- | --- |
| `~name ASC` | Alphabetical by the submitted name. With PHP's `intl` extension accents sort as letters (*adam, Ärni, Zoë*). |
| `~age DESC LIMIT 2` | The two highest ages; values that are numbers compare as numbers. |
| `~town* ASC, ~name ASC` | By the mandatory field `town_mandatory`, then by name. |
| `id DESC` | Unchanged: a database column, sorted by the database. |

## Filter by a submitted field

Position **d** accepts `~field=value` (equal) or `~field~=text` (contains, ignoring case). Join several conditions with `&&`.

```text
[name|members|ALL|~age=19 && ~name~=ad|1:dat]
```

The record filter still combines with the status in position **e** and the record selection in position **c**. Use `SELF` on a separate command when you need the ownership scope.

## A wrong command no longer breaks the page

When the database rejects a command, for example because position **i** names a column that does not exist, the message appears where the command stands and the rest of the page renders. With `$showdatcommandsqlerrors='no'` the command prints nothing. On PHP 8 the classic renderer stopped the page at that point.

## Check it works

Create three practice records, put the first example on a page and open it. Change `ASC` to `DESC` and reload: the order reverses. Replace `~name` with `~nosuchfield`: the records keep their database order, because a missing field compares as empty.
