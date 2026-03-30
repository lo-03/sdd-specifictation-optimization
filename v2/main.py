import os, sys
import argparse
from tomlkit import datetime
from storage import JSONStorage
from models import Order, Product, Demand

def print_help():
    print("🚀 v1.0 指令使用說明:")
    print(f"  {'add-prod':<15} <名稱> <箱入數> <單價>")
    print(f"  {'demand':<15} <商品ID> <使用者> <數量>")
    print(f"  {'status':<15} <商品ID>")
    print(f"  {'delete-prod':<15} <商品ID> (連帶刪除認購)")
    print(f"  {'cancel-demand':<15} <商品ID> <使用者>")
    print(f"  {'clear':<15} 重置所有資料庫內容")
    print("-"*50)
    print("範例: python main.py add-prod 蛋黃酥 10 50")
    print("="*50 + "\n")
    
def main():
    db = JSONStorage()
    parser = argparse.ArgumentParser(description="CGB-Engine v2.0")
    subparsers = parser.add_subparsers(dest="command")

    # --- [原本 v1 的指令] 保持不動 ---
    add_prod = subparsers.add_parser("add-prod")
    add_prod.add_argument("name"); add_prod.add_argument("size", type=int); add_prod.add_argument("price", type=int)

    status_cmd = subparsers.add_parser("status")
    status_cmd.add_argument("id", type=int)

    # --- [修改 v1 的 demand] 加入重複檢查 ---
    demand_cmd = subparsers.add_parser("demand")
    demand_cmd.add_argument("id", type=int); demand_cmd.add_argument("user"); demand_cmd.add_argument("qty", type=int)

    # --- [新增 v2 的指令] ---
    update_cmd = subparsers.add_parser("update-demand")
    update_cmd.add_argument("id", type=int); update_cmd.add_argument("user"); update_cmd.add_argument("qty", type=int)

    report_prod = subparsers.add_parser("report-prod")
    report_prod.add_argument("id", type=int)

    report_user = subparsers.add_parser("report-user")
    report_user.add_argument("user")

    delete_prod = subparsers.add_parser("delete-prod")
    delete_prod.add_argument("id", type=int)

    cancel_demand = subparsers.add_parser("cancel-demand")
    cancel_demand.add_argument("id", type=int); cancel_demand.add_argument("user")

    subparsers.add_parser("summary") # 新增：總覽

    clear_cmd = subparsers.add_parser("clear")
    clear_cmd.add_argument("--force", action="store_true") # 修改：加入 --force

    args = parser.parse_args()
    if not args.command:
        parser.print_help(); return

    # --- 邏輯處理區 ---
    try:
        if args.command == "add-prod":
            if args.size <= 0 or args.price < 0:
                print("❌ 錯誤: 數值必須為正數"); return
            pid = db.add_product(Product(0, args.name, args.size, args.price))
            print(f"✅ 成功上架: {args.name} (系統分配 ID: {pid})")

        elif args.command == "demand":
            # 修正處：直接從 args.qty 讀取，並加入 v2 的重複檢查
            pid, user, qty = args.id, args.user, args.qty
            
            exists = any(d.pid == pid and d.user == user for d in db.data["demands"])
            if exists:
                print(f"⚠️ 使用者 {user} 已有認購紀錄，請使用 update-demand 修改。"); return

            prod = db.data["products"].get(pid)
            if not prod:
                print(f"❌ 錯誤: 找不到商品 ID {pid}"); return

            db.add_demand(Demand(user, pid, qty))
            print(f"✅ {user} 認購成功！")

        elif args.command == "update-demand":
            # v2 新功能：修改數量
            if db.update_demand_qty(args.id, args.user, args.qty):
                print(f"✅ 已更新 {args.user} 的認購數量為 {args.qty}")
            else:
                print("❌ 找不到原始認購紀錄")

        elif args.command == "status":
            pid = args.id
            prod = db.data["products"].get(pid)
            if not prod:
                print(f"❌ 錯誤: 找不到商品 ID {pid}"); return
            relevant_demands = [d for d in db.data["demands"] if d.pid == pid]
            total_qty = sum(d.qty for d in relevant_demands)
            res = prod.get_progress(total_qty)
            print(f"--- 📦 商品狀態: {prod.name} (ID: {pid}) ---")
            print(f"📈 累計認購數: {total_qty} | 循環進度: ({res['percent']:.1f}%)")
            print(f"👥 認購清單: {[f'{d.user}({d.qty})' for d in relevant_demands]}")
        
        elif args.command == "report-prod":
            # 採購單邏輯：計算成箱數量與名單
            prod = db.data["products"].get(args.id)
            if not prod: print("❌ 找不到商品"); return
            demands = [d for d in db.data["demands"] if d.pid == args.id]
            total = sum(d.qty for d in demands)
            full_packs = total // prod.pack_size
            print(f"📋 採購清單 [{prod.name}] | 應採購: {full_packs} 箱 ({full_packs * prod.pack_size} 件)")
            # 這裡可以進一步實作誰分到了多少

        elif args.command == "report-user":
            # 取貨單邏輯：列出使用者所有參與的項目
            print(f"👤 使用者報表: {args.user}")
            relevant = [d for d in db.data["demands"] if d.user == args.user]
            for d in relevant:
                p = db.data["products"].get(d.pid)
                print(f" - {p.name if p else d.pid}: {d.qty} 件")

        elif args.command == "delete-prod":
            if db.delete_product(args.id):
                print(f"🗑️ 已刪除商品 ID {args.id} 及其認購")
            else:
                print("❌ 刪除失敗")

        elif args.command == "cancel-demand":
            if db.remove_demand(args.id, args.user):
                print(f"✅ 已取消 {args.user} 的認購")
            else:
                print("❌ 取消失敗")

        elif args.command == "summary":
            # v2 新功能：全商品總覽
            print(f"\n{'ID':<4} | {'商品名稱':<12} | {'進度'}")
            for pid, prod in db.data["products"].items():
                total = sum(d.qty for d in db.data["demands"] if d.pid == pid)
                res = prod.get_progress(total)
                tag = "[★ 可成團]" if res['is_full'] else ""
                print(f"{pid:<4} | {prod.name:<12} | {res['percent']:>5.1f}% {tag}")

        elif args.command == "clear":
            # v2 優化：帶有 --force 的清除
            if args.force or input("確定清空？(y/n): ").lower() == 'y':
                p_len, d_len = len(db.data["products"]), len(db.data["demands"])
                db.clear_all()
                print(f"🧹 已清除 {p_len} 項商品、{d_len} 筆認購。")

        else:
            parser.print_help()

    except Exception as e:
        print(f"❌ 發生非預期錯誤: {e}")

if __name__ == "__main__":
    main()