"""Haskell dil paketi — GHC 8.10+, yalnızca GHC ile gelen paketler (base, containers), runghc ile çalışır."""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="haskell",
    name="Haskell",
    aliases=("haskell",),
    weak_aliases=("ghc", "hs"),
    fence="haskell",
    year=1990,
    creator="Haskell komitesi (Simon Peyton Jones, Paul Hudak, Philip Wadler ve diğerleri)",
    paradigm="saf fonksiyonel, tembel değerlendirmeli, bildirimsel",
    typing="statik ve güçlü; Hindley-Milner tip çıkarımı, tip sınıfları (type class)",
    execution="derlenir (GHC yerel makine koduna derler); runghc ve GHCi ile yorumlanarak da çalışır",
    memory="otomatik: GHC çalışma zamanının kuşaksal (generational) çöp toplayıcısı",
    used_for="derleyiciler ve dil araçları, finans, statik analiz, araştırma, güvenilir arka uç servisleri",
    tooling="GHC + GHCi (REPL), cabal ve stack (derleme/paket), Hackage (paket deposu), HLS (editör desteği), ghcup (kurulum)",
    ext=".hs",
    version="GHC 8.10+ (Haskell 2010; base + containers)",
    card=(
        "Haskell, 1990'da bir akademik komitenin tasarladığı, saf ve tembel (lazy) değerlendirmeli, "
        "statik tipli bir fonksiyonel programlama dilidir; adını mantıkçı Haskell Curry'den alır. "
        "Hindley-Milner tabanlı tip çıkarımı sayesinde çoğu tip yazılmadan bulunur; aşırı yükleme tip "
        "sınıflarıyla (type class), modelleme cebirsel veri tipleri ve desen eşlemeyle yapılır. "
        "Yan etkiler IO gibi monadik tiplerle tip sisteminde ayrılır: saf bir fonksiyon aynı girdiye her "
        "zaman aynı çıktıyı verir ve değerler değiştirilemez. Bellek, GHC çalışma zamanının kuşaksal çöp "
        "toplayıcısıyla yönetilir; tembellik yüzünden biriken değerlendirilmemiş ifadeler (thunk) beklenmedik "
        "bellek kullanımına yol açabilir. Eşzamanlılık için GHC çok hafif iş parçacıkları (forkIO), MVar ve "
        "yazılımsal işlemsel bellek (STM) sunar; -threaded ile derlenip +RTS -N ile çalıştırılınca "
        "birden çok çekirdeği kullanır. "
        "Derleyici, finans ve doğruluğun kritik olduğu yazılımlarda güçlüdür; paketler Hackage'de "
        "yayımlanır, cabal ve stack ile yönetilir."
    ),
    pitfalls=(
        "`head` ve `tail` kısmi fonksiyonlardır: `head []` çalışma anında çöker; desen eşleme ya da `Data.Maybe.listToMaybe` kullan.",
        "Tembel `foldl (+) 0 [1 .. 10000000]` (özellikle optimizasyonsuz derlemede) dev bir thunk zinciri biriktirebilir; katı `Data.List.foldl'` kullan.",
        "Negatif sayı argüman olurken parantez ister: `abs -3` bir çıkarma olarak ayrıştırılır, `abs (-3)` yazılmalı.",
        "`/` yalnızca kesirli tiplerde tanımlıdır: `(7 :: Int) / 2` derlenmez; tam sayılarda `div`/`mod` (negatifte aşağı yuvarlar) ya da `quot`/`rem` kullan.",
        "`print \"Ada\"` metni `show` ile tırnaklı (`\"Ada\"`) yazar; metni olduğu gibi basmak için `putStrLn` kullan.",
    ),
    filename="main.hs",
    run_cmd="runghc main.hs",
    toolchain="GHC (ghcup ile kurulur; runghc GHC ile gelir)",
    comment="--",
    index_base=0,
    snippets={
        "hello": '''main :: IO ()
main = putStrLn "Merhaba, nexus!"''',
        "fibonacci": '''-- Sonsuz, tembel Fibonacci listesi; take ile ilk 10 eleman alınır.
fibs :: [Integer]
fibs = 0 : 1 : zipWith (+) fibs (drop 1 fibs)

main :: IO ()
main = putStrLn (unwords (map show (take 10 fibs)))''',
        "factorial": '''factorial :: Integer -> Integer
factorial n = product [1 .. n]

main :: IO ()
main = putStrLn ("10! = " ++ show (factorial 10))''',
        "primes": '''isPrime :: Int -> Bool
isPrime n
  | n < 2 = False
  | otherwise = all (\\d -> n `mod` d /= 0) (takeWhile (\\d -> d * d <= n) [2 ..])

main :: IO ()
main = putStrLn (unwords (map show (filter isPrime [2 .. 30])))''',
        "fizzbuzz": '''fizzBuzz :: Int -> String
fizzBuzz n
  | n `mod` 15 == 0 = "FizzBuzz"
  | n `mod` 3 == 0 = "Fizz"
  | n `mod` 5 == 0 = "Buzz"
  | otherwise = show n

main :: IO ()
main = mapM_ (putStrLn . fizzBuzz) [1 .. 15]''',
        "reverse": '''main :: IO ()
main = putStrLn (reverse "nexus")''',
        "sort": '''import Data.List (sort)

numbers :: [Int]
numbers = [5, 3, 8, 1, 9, 2]

main :: IO ()
main = putStrLn (unwords (map show (sort numbers)))''',
        "wordcount": '''import qualified Data.Map.Strict as Map

main :: IO ()
main = do
  let text = "elma armut elma kiraz armut elma"
      counts = Map.fromListWith (+) [(w, 1 :: Int) | w <- words text]
  -- Map anahtarları sıralı tutar; toList alfabetik sırayla döner.
  mapM_ putStrLn [w ++ ": " ++ show c | (w, c) <- Map.toList counts]''',
        "class": '''-- Kayıt (record) tipi: alanlar erişim fonksiyonlarıdır.
data Player = Player
  { name :: String
  , score :: Int
  }

-- Haskell'de class bir tip sınıfıdır (arayüze benzer).
class Describable a where
  describe :: a -> String

instance Describable Player where
  describe p = name p ++ ": " ++ show (score p) ++ " puan"

main :: IO ()
main = putStrLn (describe (Player {name = "Ada", score = 36}))''',
        "file": '''main :: IO ()
main = do
  writeFile "nexus_demo.txt" "nexus\\n"
  content <- readFile "nexus_demo.txt"
  putStr content''',
        "error": '''import Text.Read (readMaybe)

-- readMaybe ayrıştıramazsa istisna atmak yerine Nothing döndürür.
main :: IO ()
main = case readMaybe "abc" :: Maybe Int of
  Just n -> print n
  Nothing -> putStrLn "Hata bulundu"''',
        "gcd": '''euclid :: Int -> Int -> Int
euclid a 0 = a
euclid a b = euclid b (a `mod` b)

main :: IO ()
main = putStrLn ("gcd(48, 18) = " ++ show (euclid 48 18))''',
        "binsearch": '''import Data.Sequence (Seq)
import qualified Data.Sequence as Seq

-- Data.Sequence indekse O(log n) erişim sağlar (listede !! O(n)).
binarySearch :: Seq Int -> Int -> Maybe Int
binarySearch items target = go 0 (Seq.length items - 1)
  where
    go low high
      | low > high = Nothing
      | otherwise =
          let mid = (low + high) `div` 2
              value = Seq.index items mid
          in case compare value target of
               EQ -> Just mid
               LT -> go (mid + 1) high
               GT -> go low (mid - 1)

main :: IO ()
main = case binarySearch (Seq.fromList [1, 3, 5, 7, 9, 11]) 7 of
  Just index -> putStrLn ("Bulundu: indeks " ++ show index)
  Nothing -> putStrLn "Bulunamadi"''',
        "palindrome": '''isPalindrome :: String -> Bool
isPalindrome s = s == reverse s

main :: IO ()
main = do
  let word = "kayak"
  if isPalindrome word
    then putStrLn (word ++ " bir palindrom")
    else putStrLn (word ++ " palindrom degil")''',
    },
    notes={
        "class": "Haskell'de nesne yönelimli sınıf yoktur: veri `data` kayıt tipiyle, ortak davranış tip sınıfı (`class` + `instance`) ile tanımlanır.",
        "file": "`readFile` tembeldir; aynı dosyayı okuyup içeriği tüketmeden üzerine yazmak \"resource busy (file is locked)\" hatası verir.",
        "error": "Saf kodda hatalar `Maybe`/`Either` ile ifade edilir; IO istisnaları için `Control.Exception.try` kullanılır.",
        "gcd": "Prelude'de hazır `gcd` fonksiyonu da vardır: `gcd 48 18` sonucu 6'dır.",
    },
    range_print='''import Control.Monad (forM_)

main :: IO ()
main = forM_ [@A@ .. @B@ :: Int] $ \\i ->
  print i''',
    range_sum='''main :: IO ()
main = print (sum [@A@ .. @B@ :: Integer])''',
    loop_print='''main :: IO ()
main = mapM_ print [i | i <- [@A@ .. @B@ :: Int], @COND@]''',
    loop_sum='''main :: IO ()
main = print (sum [i | i <- [@A@ .. @B@ :: Integer], @COND@])''',
    cond_mod="i `mod` @K@ == 0",
    cond_notmod="i `mod` @K@ /= 0",
    cond_and="@X@ && @Y@",
    syntax={
        "yorum": '''-- tek satırlık yorum
{- çok satırlı
   yorum -}
-- | Haddock belge yorumu (fonksiyonun üstüne yazılır)''',
        "degisken": '''age :: Int
age = 36                 -- üst düzey bağlama; değeri değiştirilemez

main = do
  let name = "Ada"       -- do bloğu içinde yerel bağlama
  putStrLn name''',
        "sabit": '''maxSize :: Int
maxSize = 100  -- Haskell'de her bağlama zaten değişmezdir''',
        "fonksiyon": '''add :: Int -> Int -> Int
add a b = a + b

square x = x * x   -- tip çıkarımı: Num a => a -> a''',
        "kosul": '''sign :: Int -> String
sign x
  | x > 0 = "pozitif"
  | x == 0 = "sifir"
  | otherwise = "negatif"

label x = if even x then "cift" else "tek"''',
        "dongu_for": '''import Control.Monad (forM_)

forM_ [1 .. 5] $ \\i ->
  print i

mapM_ print [1 .. 5]   -- aynı iş, tek satırda''',
        "dongu_while": '''-- while yoktur: özyineleme ya da until kullanılır.
countdown :: Int -> IO ()
countdown n
  | n > 0 = print n >> countdown (n - 1)
  | otherwise = return ()

until (> 100) (* 2) 1   -- 128''',
        "liste": '''items = [1, 2, 3] :: [Int]
more = 0 : items ++ [4]          -- yeni liste üretir: [0,1,2,3,4]
second = items !! 1              -- indeks 0'dan başlar
squares = [x * x | x <- items]   -- liste kavrama
evens = filter even items''',
        "sozluk": '''import qualified Data.Map.Strict as Map

ages = Map.fromList [("Ada", 36), ("Linus", 54)]
ages2 = Map.insert "Grace" 85 ages        -- yeni Map döner
adaAge = Map.findWithDefault 0 "Ada" ages2
maybeAge = Map.lookup "Bob" ages2         -- Nothing''',
        "metin": '''import Data.Char (toUpper)

name = "nexus"
greeting = "Merhaba, " ++ name ++ "!"
upper = map toUpper name                  -- "NEXUS"
parts = words "a b c"                     -- ["a","b","c"]; ters işlem: unwords''',
        "sinif": '''data Point = Point { px :: Double, py :: Double }
  deriving (Show, Eq)

class Shape a where              -- tip sınıfı (arayüze benzer)
  area :: a -> Double

instance Shape Point where
  area _ = 0''',
        "hata": '''import Control.Exception (ArithException, evaluate, try)

main = do
  r <- try (evaluate (10 `div` (0 :: Int)))
  case r of
    Left err -> putStrLn ("Hata: " ++ show (err :: ArithException))
    Right v -> print v''',
        "import": '''import Data.List (sort, nub)
import qualified Data.Map.Strict as Map
import Data.Char (toUpper, isDigit)
import System.IO''',
        "giris": '''name <- getLine              -- do bloğu içinde; IO String
age <- readLn :: IO Int      -- satırı okuyup sayıya çevirir''',
        "lambda": '''square = \\x -> x * x
doubled = map (\\x -> x * 2) [1, 2, 3]   -- [2,4,6]
tripled = map (* 3) [1, 2, 3]           -- bölümleme (section): [3,6,9]''',
    },
    extras={
        "http_get": '''-- http-conduit paketi gerekir (GHC ile gelmez): cabal install --lib http-conduit
import qualified Data.ByteString.Lazy as BL
import Network.HTTP.Simple (getResponseBody, getResponseStatusCode, httpLBS, parseRequest)

main :: IO ()
main = do
  request <- parseRequest "https://example.com"
  response <- httpLBS request
  print (getResponseStatusCode response)
  print (BL.length (getResponseBody response))''',
        "json": '''{-# LANGUAGE DeriveGeneric #-}
-- aeson paketi gerekir (GHC ile gelmez): cabal install --lib aeson
import Data.Aeson (FromJSON, ToJSON, decode, encode)
import qualified Data.ByteString.Lazy.Char8 as BL
import GHC.Generics (Generic)

data Player = Player { name :: String, score :: Int }
  deriving (Show, Generic)

instance ToJSON Player
instance FromJSON Player

main :: IO ()
main = do
  let text = encode (Player "Ada" 36)
  BL.putStrLn text                       -- JSON metni
  print (decode text :: Maybe Player)    -- Just (Player {...})''',
        "async": '''import Control.Concurrent (forkIO, newEmptyMVar, putMVar, takeMVar, threadDelay)

fetch :: String -> Int -> IO String
fetch name delayMs = do
  threadDelay (delayMs * 1000)   -- mikrosaniye cinsinden
  return (name ++ " bitti")

main :: IO ()
main = do
  a <- newEmptyMVar
  b <- newEmptyMVar
  _ <- forkIO (fetch "a" 200 >>= putMVar a)
  _ <- forkIO (fetch "b" 100 >>= putMVar b)
  results <- mapM takeMVar [a, b]   -- ikisini de bekler
  print results
-- async paketi (GHC ile gelmez) concurrently / mapConcurrently sunar.''',
        "web_server": '''{-# LANGUAGE OverloadedStrings #-}
-- scotty paketi gerekir (GHC ile gelmez): cabal install --lib scotty
import Web.Scotty (get, scotty, text)

main :: IO ()
main = scotty 8080 $
  get "/" $
    text "Merhaba, nexus!"''',
        "cli_args": '''import System.Environment (getArgs, getProgName)
import System.Exit (exitFailure)

main :: IO ()
main = do
  args <- getArgs
  case args of
    [name] -> putStrLn ("Merhaba, " ++ name ++ "!")
    _ -> do
      prog <- getProgName
      putStrLn ("Kullanim: " ++ prog ++ " <isim>")
      exitFailure''',
        "datetime": '''-- time paketi GHC ile birlikte gelir.
import Data.Time (addDays, defaultTimeLocale, formatTime, getZonedTime, localDay, zonedTimeToLocalTime)

main :: IO ()
main = do
  now <- getZonedTime
  putStrLn (formatTime defaultTimeLocale "%d.%m.%Y %H:%M" now)
  let today = localDay (zonedTimeToLocalTime now)
  print (addDays 7 today)''',
        "random": '''-- random paketi gerekir (GHC ile gelmez): cabal install --lib random
import System.Random (randomRIO)

main :: IO ()
main = do
  dice <- randomRIO (1, 6 :: Int)
  print dice
  let choices = ["tas", "kagit", "makas"]
  idx <- randomRIO (0, length choices - 1)
  putStrLn (choices !! idx)''',
        "unit_test": '''import Control.Monad (unless)
import System.Exit (exitFailure)

add :: Int -> Int -> Int
add a b = a + b

main :: IO ()
main = do
  unless (add 2 3 == 5) $ do
    putStrLn "BASARISIZ: add 2 3 /= 5"
    exitFailure
  putStrLn "Tum testler gecti"
-- Gerçek projelerde: hspec veya tasty + QuickCheck (özellik tabanlı test).''',
        "input": '''import System.IO (hFlush, stdout)

main :: IO ()
main = do
  putStr "Adin: "
  hFlush stdout
  name <- getLine
  putStrLn ("Merhaba, " ++ name ++ "!")''',
        "thread": '''import Control.Concurrent (forkIO, newEmptyMVar, putMVar, takeMVar)
import Control.Monad (forM)

work :: Int -> Int
work n = n * n

-- Gerçek paralellik için: ghc -threaded main.hs && ./main +RTS -N
main :: IO ()
main = do
  vars <- forM [0 .. 4] $ \\n -> do
    var <- newEmptyMVar
    _ <- forkIO (putMVar var $! work n)
    return var
  results <- mapM takeMVar vars
  print results''',
        "game_loop": '''import Control.Concurrent (threadDelay)
import Text.Printf (printf)

data World = World { posX :: Double, speed :: Double }

update :: Double -> World -> World
update dt w = w { posX = posX w + speed w * dt }

loop :: Int -> World -> IO ()
loop 0 _ = return ()
loop frames world = do
  let next = update (1 / 60) world     -- güncelle
  printf "x = %.2f\\n" (posX next)      -- çiz
  threadDelay 16667                    -- ~60 kare/sn
  loop (frames - 1) next

main :: IO ()
main = loop 60 (World 0 40)''',
        "3d": '''-- Bir küpün OBJ dosyasını yazar (Blender ve benzeri araçlarla açılır).
vertices :: [(Int, Int, Int)]
vertices = [(x, y, z) | x <- [0, 1], y <- [0, 1], z <- [0, 1]]

faces :: [[Int]]
faces = [[1, 2, 4, 3], [5, 7, 8, 6], [1, 5, 6, 2], [3, 4, 8, 7], [1, 3, 7, 5], [2, 6, 8, 4]]

main :: IO ()
main = do
  let vLines = [unwords ["v", show x, show y, show z] | (x, y, z) <- vertices]
      fLines = ["f " ++ unwords (map show f) | f <- faces]
  writeFile "cube.obj" (unlines (vLines ++ fLines))
  putStrLn "cube.obj kaydedildi"''',
    },
    keywords=(
        "case", "class", "data", "default", "deriving", "do", "else", "foreign", "if", "import",
        "in", "infix", "infixl", "infixr", "instance", "let", "module", "newtype", "of", "then",
        "type", "where", "qualified", "as", "hiding", "forall", "family", "mdo", "rec",
    ),
    builtins=(
        "putStrLn", "putStr", "print", "getLine", "readLn", "readFile", "writeFile", "show",
        "read", "readMaybe", "map", "filter", "foldr", "foldl", "zip", "zipWith", "lines",
        "unlines", "words", "unwords", "length", "reverse", "concat", "concatMap", "sum",
        "product", "maximum", "minimum", "take", "drop", "takeWhile", "dropWhile", "span", "elem",
        "lookup", "replicate", "iterate", "fst", "snd", "head", "tail", "null", "not",
        "otherwise", "mapM_", "mapM", "forM_", "return", "pure", "fmap", "div", "mod",
        "fromIntegral", "maybe", "either", "error", "seq", "id", "const", "flip", "Just",
        "Nothing", "Left", "Right", "Maybe", "Either", "Int", "Integer", "Double", "Bool", "Char",
        "String", "IO", "Show", "Eq", "Ord", "Num", "Functor", "Monad", "Prelude",
    ),
    signatures=(
        "main :: IO ()", ":: IO ()", "putStrLn ", "mapM_ ", "import qualified ", "deriving (",
        "{-# LANGUAGE", " = do", "`mod`", "| otherwise", "<$>",
    ),
)
