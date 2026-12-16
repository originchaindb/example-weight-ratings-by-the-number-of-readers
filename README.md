# Weight ratings by the number of readers

**Book subscriptions** · [Watch the animated Workbench lesson](https://originchaindb.com/university/#3702) · [Market Store](https://originchaindb.com/university/animated/market-store/index.html#weight-ratings-by-the-number-of-readers)

**Should one reader carry the same weight as nine?** An editor sees a five star series and a three star series. Averaging those scores equally would give each series the same influence.

Imagine a ballot box. Put one slip in for each reader, repeating the score as many times as it was given.

## Get the project

Use Python 3.12. The included sample is fictional. You can start with the offline preview without credentials.

```sh
git clone https://github.com/originchaindb/example-weight-ratings-by-the-number-of-readers.git
cd example-weight-ratings-by-the-number-of-readers
python3 -m venv .venv
source .venv/bin/activate
python run.py --check
```

On Windows activate the environment with `.venv\Scripts\Activate.ps1`. The preview uses SQLite in memory. For the actual OriginChainDB exercise, continue below.

## Sample data

The editable input is [sample.json](sample.json). Each row has a unique `id`.

| id | stars | votes |
| --- | --- | --- |
| SeriesA | 5 | 1 |
| SeriesB | 3 | 9 |

## Connect OriginChainDB

1. Create or choose a **development** database in [OriginChainDB](https://originchaindb.com/). Open **Connect** and copy its complete HTTPS database URL. Use a database access token that can create, insert into and read the sample table. Leave production data out of the exercise.
2. In a Bash or Zsh terminal, install the [Python SDK](https://github.com/originchaindb/originchaindb-python) and set the connection for this session. Paste the token at the hidden prompt. Keep it out of files and source control.

```sh
python -m pip install -r requirements.txt
export OC_URL='https://replace-with-the-database-address-from-Connect'
printf 'Database token > '
read -rs OC_TOKEN
echo
export OC_TOKEN
python run.py --live --load --check
```

3. The first load creates `unishop.reviews` and inserts the sample. Rerun with `python run.py --live --check` to read it without loading again. If a load fails partway, inspect that table first and start the exercise in a fresh sandbox. The script never drops an existing table.
4. To follow along in Workbench instead, open SQL and run [workbench.sql](workbench.sql) one statement at a time. Skip CREATE and INSERT if the sample already exists.

## Read the results

### 1. Inspect the data

```sql
SELECT AVG(stars) AS simple_mean
FROM unishop.reviews;
```

Average the two series scores directly. Four stars is the answer for a typical series in this sample.

### 2. Answer the question

```sql
SELECT SUM(stars * votes) AS points, SUM(votes) AS readers
FROM unishop.reviews;
```

Multiply each rating by its votes. We have thirty two points from ten readers, or three point two per reader.

```json
[
  {
    "points": 32,
    "readers": 10
  }
]
```

[expected.json](expected.json) contains both results captured on OriginChainDB. The check compares row values and counts without requiring a particular display order.


## Try a change

Choose the unit before averaging. A question about readers and a question about series can both have honest, different answers.

Edit a local copy of `sample.json` and run `python run.py`. Leave off `--check` when you change the input. For a new connected run, use a fresh development database. Clear the terminal variables when you finish with `unset OC_TOKEN OC_URL`.
