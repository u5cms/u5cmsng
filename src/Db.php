<?php
namespace U5;

use PDO;
use PDOStatement;

/**
 * Database access through PDO with real UTF-8.
 *
 * Earlier releases connected with SET NAMES latin1 (MariaDB's latin1 is
 * Windows-1252) and stored text in utf8 columns, so the stored characters are
 * correct Unicode. Reading them as utf8mb4 therefore needs no conversion.
 * Characters outside Windows-1252 were stored as numeric HTML references by
 * the browsers; Text::legacySafe() keeps writing them that way so the database
 * stays readable by an older release (rollback).
 */
final class Db
{
    private PDO $pdo;
    private Config $config;

    public function __construct(Config $config)
    {
        $this->config = $config;
        $host = (string)$config->get('host');
        $port = null;
        $socket = null;
        if (str_starts_with($host, '/')) { $socket = $host; }
        elseif (preg_match('/^(.*):(\d+)$/', $host, $m)) { $host = $m[1]; $port = (int)$m[2]; }
        elseif (preg_match('/^(.*):(\/.*)$/', $host, $m)) { $host = $m[1]; $socket = $m[2]; }
        $dsn = 'mysql:' . ($socket ? 'unix_socket=' . $socket : 'host=' . $host . ($port ? ';port=' . $port : ''))
             . ';dbname=' . $config->get('db') . ';charset=utf8mb4';
        $this->pdo = new PDO($dsn, (string)$config->get('username'), (string)$config->get('password'), [
            PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
            PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
            PDO::ATTR_EMULATE_PREPARES => true,
            PDO::ATTR_STRINGIFY_FETCHES => true,
        ]);
    }

    public function pdo(): PDO { return $this->pdo; }

    public function run(string $sql, array $params = []): PDOStatement
    {
        if (!$params) return $this->pdo->query($sql);
        $st = $this->pdo->prepare($sql);
        $st->execute($params);
        return $st;
    }

    public function all(string $sql, array $params = []): array { return $this->run($sql, $params)->fetchAll(); }

    public function one(string $sql, array $params = []): ?array
    {
        $row = $this->run($sql, $params)->fetch();
        return $row === false ? null : $row;
    }

    public function value(string $sql, array $params = [])
    {
        $v = $this->run($sql, $params)->fetchColumn();
        return $v === false ? null : $v;
    }

    public function exec(string $sql, array $params = []): int { return $this->run($sql, $params)->rowCount(); }

    public function quote(string $s): string { return $this->pdo->quote($s); }

    public function lastId(): int { return (int)$this->pdo->lastInsertId(); }

    public function tableExists(string $table): bool
    {
        return (bool)$this->value('SELECT COUNT(*) FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME=?', [$table]);
    }

    public function columnExists(string $table, string $column): bool
    {
        return (bool)$this->value('SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME=? AND COLUMN_NAME=?', [$table, $column]);
    }

    /** Text written by NG, made storable and readable for older releases. */
    public function text(?string $s): string
    {
        $s = (string)$s;
        return $this->config->notNo('u5ng_legacy_safe_writes') ? Text::legacySafe($s) : $s;
    }

    public function transaction(callable $fn)
    {
        $this->pdo->beginTransaction();
        try { $r = $fn($this); $this->pdo->commit(); return $r; }
        catch (\Throwable $e) { $this->pdo->rollBack(); throw $e; }
    }
}
