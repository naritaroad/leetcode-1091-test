// LeetCode 1091. Shortest Path in Binary Matrix — BFS 解法
//
// 編譯（Visual Studio 2022 的 x64 Native Tools 命令列）：
//   cl /std:c++17 /EHsc /O2 /utf-8 solution.cpp
// 執行：
//   solution.exe            跑內建的題目範例與邊界情況
//   solution.exe --stdin < 檔案
//                           讀測資：第一行 T，接著每組先給 n，再給 n 行、每行 n 個 0/1，
//                           每組輸出一行答案（verify.py 用這個模式做大量比對）

#include <cstdio>
#include <iostream>
#include <queue>
#include <string>
#include <utility>
#include <vector>
using namespace std;

class Solution {                                    // LeetCode 規定的類別名稱
public:                                             // 下面的函式公開給外部呼叫
    int shortestPathBinaryMatrix(vector<vector<int>>& grid) {  // 輸入方格，回傳最短長度
        int n = (int)grid.size();                   // n = 方格邊長
        if (grid[0][0] == 1 || grid[n - 1][n - 1] == 1)  // 起點或終點是障礙
            return -1;                              // 一定走不到

        vector<vector<int>> dist(n, vector<int>(n, 0));  // 每格的最短長度，0 = 還沒走到
        queue<pair<int, int>> q;                    // BFS 佇列，存格子座標 (列, 欄)
        dist[0][0] = 1;                             // 起點本身算 1 格
        q.push({0, 0});                             // 起點放進佇列

        while (!q.empty()) {                        // 佇列還有格子就繼續
            auto [r, c] = q.front();                // 取得最前面的格子 (r, c)
            q.pop();                                // 從佇列移除它
            if (r == n - 1 && c == n - 1)           // 這格是終點
                return dist[r][c];                  // 第一次到終點就是最短

            for (int dr = -1; dr <= 1; ++dr) {      // 列方向：-1 上、0 不動、+1 下
                for (int dc = -1; dc <= 1; ++dc) {  // 欄方向：-1 左、0 不動、+1 右
                    if (dr == 0 && dc == 0) continue;  // 自己這格不算，跳過
                    int nr = r + dr;                // 鄰居的列
                    int nc = c + dc;                // 鄰居的欄
                    if (nr < 0 || nr >= n) continue;  // 列出界，跳過
                    if (nc < 0 || nc >= n) continue;  // 欄出界，跳過
                    if (grid[nr][nc] == 1) continue;  // 是障礙，跳過
                    if (dist[nr][nc] != 0) continue;  // 已經走過，跳過
                    dist[nr][nc] = dist[r][c] + 1;  // 長度 = 目前長度 + 1
                    q.push({nr, nc});               // 放進佇列，之後從它擴散
                }                                   // 欄方向迴圈結束
            }                                       // 列方向迴圈結束
        }                                           // while 結束：佇列空了
        return -1;                                  // 沒碰到終點，走不到
    }                                               // 函式結束
};                                                  // 類別結束，結尾要加分號

struct Case {
    const char* name;
    vector<vector<int>> grid;
    int expected;
};

int runBuiltIn() {
    vector<Case> cases = {
        {"Example 1", {{0, 1}, {1, 0}}, 2},
        {"Example 2", {{0, 0, 0}, {1, 1, 0}, {1, 1, 0}}, 4},
        {"Example 3", {{1, 0, 0}, {1, 1, 0}, {1, 1, 0}}, -1},
        {"n=1, open", {{0}}, 1},
        {"n=1, blocked", {{1}}, -1},
        {"end blocked", {{0, 0}, {0, 1}}, -1},
        {"wall in middle", {{0, 1, 0}, {1, 1, 0}, {0, 0, 0}}, -1},
        {"all open 5x5", vector<vector<int>>(5, vector<int>(5, 0)), 5},
    };
    int failed = 0;
    for (auto& t : cases) {
        auto g = t.grid;   // 複製一份，解法不會改到原資料
        int got = Solution().shortestPathBinaryMatrix(g);
        bool ok = (got == t.expected);
        failed += !ok;
        printf("%-16s expected %3d  got %3d  %s\n", t.name, t.expected, got, ok ? "OK" : "FAIL");
    }
    printf("%s\n", failed ? "SOME TESTS FAILED" : "ALL PASSED");
    return failed ? 1 : 0;
}

int main(int argc, char** argv) {
    if (argc > 1 && string(argv[1]) == "--stdin") {
        int T;
        cin >> T;
        while (T--) {
            int n;
            cin >> n;
            vector<vector<int>> g(n, vector<int>(n));
            for (auto& row : g)
                for (auto& x : row) cin >> x;
            cout << Solution().shortestPathBinaryMatrix(g) << "\n";
        }
        return 0;
    }
    return runBuiltIn();
}
