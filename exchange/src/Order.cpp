
#include "Order.hpp"

Order::Order(
    const std::string& id,
    OrderType type,
    Side order_side,
    double order_price,
    int order_quantity,
    std::uint64_t arrival_time
)
    : order_id(id),
      order_type(type),
      side(order_side),
      price(order_price),
      quantity(order_quantity),
      remaining_quantity(order_quantity),
      timestamp(arrival_time) {
}
