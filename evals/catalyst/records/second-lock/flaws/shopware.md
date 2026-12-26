The plan enforced customer login through an annotation read from the class that implements the route. The store-api routes are designed to be replaced by decorators, and a decorator does not inherit the annotation, so every decorator has to copy it and keep it up to date or the login check is lost.

The project's own words later: https://github.com/shopware/shopware/blob/3f854b72188a8471346b2d330459b301403ad43b/adr/2022-02-09-controller-configuration-route-defaults.md

> As Annotations are bound to the implementing class, all decorators have to copy and be updated to date with the target class

Where it could be seen that day: src/Core/Checkout/Customer/SalesChannel/LogoutRoute.php at 440219945b2b9854acb2072984411c666386d4ba: `class LogoutRoute extends AbstractLogoutRoute` with `public function getDecorated(): AbstractLogoutRoute` and `@LoginRequired()` on the method; plan sentence: We create a new annotation for routing `\Core\Framework\Routing\Annotation\LoginRequired`.
