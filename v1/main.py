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

    # 建立解析器
    parser = argparse.ArgumentParser(description="🚀 SDD 規範優化工具 v1.0")
    subparsers = parser.add_subparsers(dest="command", help="可用指令")

    # [add-prod] 指令
    add_parser = subparsers.add_parser("add-prod", help="上架新商品")
    add_parser.add_argument("name", type=str, help="商品名稱")
    add_parser.add_argument("size", type=int, help="箱入數 (需為正整數)")
    add_parser.add_argument("price", type=int, help="單價")

    # [demand] 指令
    demand_parser = subparsers.add_parser("demand", help="認購商品")
    demand_parser.add_argument("id", type=int, help="商品 ID")
    demand_parser.add_argument("user", type=str, help="使用者名稱")
    demand_parser.add_argument("quantity", type=int, help="認購數量")

    # [status] 指令
    status_parser = subparsers.add_parser("status", help="查看商品目前認購狀態")
    status_parser.add_argument("id", type=int, help="商品 ID")

    # [delete-prod] 指令
    del_prod_parser = subparsers.add_parser("delete-prod", help="刪除商品及其認購紀錄")
    del_prod_parser.add_argument("id", type=int, help="商品 ID")

    # [cancel-demand] 指令
    cancel_parser = subparsers.add_parser("cancel-demand", help="取消特定使用者的認購")
    cancel_parser.add_argument("id", type=int, help="商品 ID")
    cancel_parser.add_argument("user", type=str, help="使用者名稱")

    # [clear] 指令
    subparsers.add_parser("clear", help="重置所有資料庫內容")

    # 解析參數
    args = parser.parse_args()

    # --- 邏輯處理區 ---
    try:
        if args.command == "add-prod":
            if args.size <= 0 or args.price < 0:
                print("❌ 錯誤: 數值必須為正數")
                return
            pid = db.add_product(Product(0, args.name, args.size, args.price))
            print(f"✅ 成功上架: {args.name} (系統分配 ID: {pid})")

        elif args.command == "demand":
            pid, user, qty = args.id, args.user, args.quantity
            if qty <= 0:
                print("❌ 錯誤: 認購數量必須大於 0")
                return

            prod = db.data["products"].get(pid)
            if not prod:
                print(f"❌ 錯誤: 找不到商品 ID {pid}")
                return

            db.add_demand(Demand(user, pid, qty))
            all_demands = [d for d in db.data["demands"] if d.pid == pid]
            total_qty = sum(d.qty for d in all_demands)
            res = prod.get_progress(total_qty)
            
            print(f"\n✅ {user} 認購成功！")
            print(f"📦 商品: {prod.name} | 此次認購: {qty}")
            print(f"📊 目前總計: {total_qty} (第 {res['cycle']} 箱進度: {res['percent']:.1f}%)")
            if res['is_full']:
                print("🎊 恭喜！本箱已達標，可以準備成團囉！")

        elif args.command == "status":
            pid = args.id
            prod = db.data["products"].get(pid)
            if not prod:
                print(f"❌ 錯誤: 找不到商品 ID {pid}")
                return
            
            relevant_demands = [d for d in db.data["demands"] if d.pid == pid]
            total_qty = sum(d.qty for d in relevant_demands)
            res = prod.get_progress(total_qty)
            
            print(f"--- 📦 商品狀態: {prod.name} (ID: {pid}) ---")
            print(f"💰 單價: {prod.price} | 每箱容量: {prod.pack_size}")
            print(f"📈 累計認購數: {total_qty}")
            print(f"📊 循環進度: 第 {res['cycle']} 箱 ({res['percent']:.1f}%)")
            print(f"👥 認購清單: {[f'{d.user}({d.qty})' for d in relevant_demands]}")

        elif args.command == "delete-prod":
            if db.delete_product(args.id):
                print(f"🗑️ 已刪除商品 ID {args.id} 及其所有認購紀錄。")
            else:
                print(f"❌ 找不到商品 ID {args.id}")

        elif args.command == "cancel-demand":
            if db.remove_demand(args.id, args.user):
                print(f"✅ 已取消 {args.user} 對商品 {args.id} 的認購。")
            else:
                print(f"❌ 找不到該筆認購紀錄")

        elif args.command == "clear":
            if input("確定清空？(y/n): ").lower() == 'y':
                if os.path.exists(db.path): os.remove(db.path)
                print("🧹 資料已重置")

        else:
            parser.print_help()

    except Exception as e:
        print(f"❌ 發生非預期錯誤: {e}")

if __name__ == "__main__":
    main()
